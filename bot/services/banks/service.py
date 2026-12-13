"""Bank kurslari xizmati: yangilash (fon vazifasi uchun) va o'qish (bot uchun).

    refresh_due()  — saytlardan olib bazaga yozadi. Faqat fon vazifasi chaqiradi.
    get(currency)  — faqat bazadan o'qiydi, internetga murojaat qilmaydi: darhol javob.

Qoidalar (11.1 rejasi):
- bot ishga tushgandagi birinchi yangilash: hamma banklar darhol;
- keyin: bank 30 daqiqada bir yangilanadi; xato bergan bank 5 daqiqadan keyin qayta sinaladi;
- kurs mantiqiy tekshiruvdan (is_sane, CBU bilan) o'tmasa, saqlanmaydi;
- bitta bankdagi xato boshqalariga ta'sir qilmaydi;
- ko'rsatishda: 24 soatgacha oddiy, 3 kungacha ⚠️ bilan, undan eskisi yashiriladi;
  eng yaxshi kurs faqat 24 soatgacha bo'lganlar orasidan.
"""

import logging
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from bot.db.banks import BankRepository
from bot.services.banks.bankuz import BankUzProvider
from bot.services.banks.base import (
    BANKUZ,
    OPEN_DATA,
    BankProvider,
    BankRate,
    BankResult,
    BankSource,
    Freshness,
    freshness,
    sanity_problem,
)
from bot.services.banks.open_data import OpenDataProvider
from bot.services.banks.sources import BANKS
from bot.services.cbu_api import CbuApiError, fetch_rates

logger = logging.getLogger(__name__)

REFRESH_EVERY = timedelta(minutes=30)     # bank kurslari shuncha vaqtda bir yangilanadi
RETRY_AFTER_ERROR = timedelta(minutes=5)  # xato bergan bank shuncha kutadi
CHECK_EVERY_SECONDS = 5 * 60              # fon vazifasi shuncha soniyada bir uyg'onadi

CbuRates = Callable[[], Awaitable[dict[str, Decimal]]]


async def cbu_per_unit() -> dict[str, Decimal]:
    """Markaziy bank kurslari: {"USD": Decimal("12185.77"), ...} (1 birlik uchun)."""
    return {code: rate.per_unit for code, rate in (await fetch_rates()).items()}


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class BankQuote:
    """Ekranda ko'rsatiladigan bitta bank kursi."""

    bank_code: str
    bank_name: str
    rate: BankRate
    freshness: Freshness      # FRESH yoki STALE (EXPIRED ko'rsatilmaydi)


@dataclass(frozen=True)
class BankBoard:
    """Bitta valyuta bo'yicha banklar ro'yxati."""

    currency: str
    quotes: tuple[BankQuote, ...]       # sources.py tartibida
    best_buy: tuple[BankQuote, ...]     # eng qimmat sotib oluvchi(lar), faqat FRESH
    best_sell: tuple[BankQuote, ...]    # eng arzon sotuvchi(lar), faqat FRESH


@dataclass(frozen=True)
class RefreshReport:
    """Bitta yangilash natijasi (log va testlar uchun)."""

    updated: tuple[str, ...] = ()   # muvaffaqiyatli banklar kodi
    failed: tuple[str, ...] = ()    # xato bergan banklar kodi

    @property
    def attempted(self) -> int:
        return len(self.updated) + len(self.failed)


def default_providers() -> dict[str, BankProvider]:
    return {BANKUZ: BankUzProvider(), OPEN_DATA: OpenDataProvider()}


class BankRatesService:
    def __init__(
        self,
        repository: BankRepository,
        banks: list[BankSource] | None = None,
        providers: dict[str, BankProvider] | None = None,
        cbu_rates: CbuRates = cbu_per_unit,
        now: Callable[[], datetime] = utc_now,
    ) -> None:
        self._repo = repository
        self._banks = list(BANKS if banks is None else banks)
        self._providers = default_providers() if providers is None else providers
        self._cbu_rates = cbu_rates
        self._now = now
        self._failed_at: dict[str, datetime] = {}   # bank kodi -> oxirgi xato vaqti
        self._first_refresh_done = False

    async def prepare(self) -> None:
        """Bot ishga tushganda: `banks` jadvalini sources.py ga moslaydi."""
        await self._repo.sync_banks(self._banks)

    # ---------- yangilash (fon vazifasi) ----------

    async def _due_banks(self) -> list[BankSource]:
        """Yangilanishi kerak bo'lgan banklar."""
        if not self._first_refresh_done:
            return list(self._banks)    # ishga tushganda: hammasi darhol

        now = self._now()
        last = await self._repo.last_fetched()
        due = []
        for bank in self._banks:
            fetched = last.get(bank.code)
            if fetched is not None and now - fetched < REFRESH_EVERY:
                continue
            failed = self._failed_at.get(bank.code)
            if failed is not None and now - failed < RETRY_AFTER_ERROR:
                continue
            due.append(bank)
        return due

    async def _cbu(self) -> dict[str, Decimal]:
        try:
            return await self._cbu_rates()
        except CbuApiError as error:
            logger.warning("CBU kursi olinmadi (%s): bank kurslari CBU bilan solishtirilmaydi", error)
            return {}

    async def _fetch(self, banks: list[BankSource]) -> list[BankResult]:
        """Banklarni provayderlar bo'yicha guruhlab oladi. Provayder xatosi = o'sha banklar xatosi."""
        results: list[BankResult] = []
        for provider_name in dict.fromkeys(bank.provider for bank in banks):
            group = [bank for bank in banks if bank.provider == provider_name]
            provider = self._providers.get(provider_name)
            if provider is None:
                results += [BankResult(bank=b, error=f"provayder yo'q: {provider_name}") for b in group]
                continue
            try:
                results += await provider.fetch(group)
            except Exception as error:  # noqa: BLE001 - provayderlar xato chiqarmasligi kerak, ehtiyot uchun
                logger.exception("%s provayderida kutilmagan xato", provider_name)
                results += [BankResult(bank=b, error=f"kutilmagan xato: {error.__class__.__name__}")
                            for b in group]
        return results

    async def _save(self, result: BankResult, cbu: dict[str, Decimal]) -> bool:
        """Bitta bank natijasini tekshirib saqlaydi. Muvaffaqiyat: kamida bitta kurs saqlandi."""
        bank = result.bank
        if result.error:
            return False   # provayder allaqachon logga yozgan

        good = []
        for rate in result.rates:
            problem = sanity_problem(rate, cbu.get(rate.currency))
            if problem is None:
                good.append(rate)
            else:
                logger.warning("%s: kurs rad etildi: %s", bank.name, problem)
        if not good:
            logger.warning("%s: saqlashga yaroqli kurs yo'q", bank.name)
            return False

        try:
            await self._repo.save_rates(bank.code, good, self._now())
        except Exception:
            logger.exception("%s: kurslarni bazaga yozib bo'lmadi", bank.name)
            return False
        return True

    async def refresh_due(self) -> RefreshReport:
        """Vaqti kelgan banklarni yangilaydi. Fon vazifasi har CHECK_EVERY_SECONDS da chaqiradi."""
        due = await self._due_banks()
        self._first_refresh_done = True
        if not due:
            logger.debug("Bank kurslari: yangilash vaqti kelmagan")
            return RefreshReport()

        cbu = await self._cbu()
        updated, failed = [], []
        for result in await self._fetch(due):
            if await self._save(result, cbu):
                updated.append(result.bank)
                self._failed_at.pop(result.bank.code, None)
            else:
                failed.append(result.bank)
                self._failed_at[result.bank.code] = self._now()

        message = "Bank kurslari yangilandi: %d/%d"
        if failed:
            logger.warning(message + " (xato: %s)", len(updated), len(due),
                           ", ".join(bank.name for bank in failed))
        else:
            logger.info(message, len(updated), len(due))
        return RefreshReport(updated=tuple(b.code for b in updated), failed=tuple(b.code for b in failed))

    # ---------- o'qish (bot) ----------

    async def get(self, currency: str) -> BankBoard:
        """Bazadagi kurslar: eskirganlari yashirilgan, eng yaxshilari ajratilgan."""
        now = self._now()
        quotes = []
        for stored in await self._repo.latest(currency):
            state = freshness(stored.rate.updated_at, now)
            if state is Freshness.EXPIRED:
                continue
            quotes.append(BankQuote(stored.bank_code, stored.bank_name, stored.rate, state))

        fresh = [quote for quote in quotes if quote.freshness is Freshness.FRESH]
        best_buy: tuple[BankQuote, ...] = ()
        best_sell: tuple[BankQuote, ...] = ()
        if fresh:
            top = max(quote.rate.buy for quote in fresh)
            low = min(quote.rate.sell for quote in fresh)
            best_buy = tuple(quote for quote in fresh if quote.rate.buy == top)
            best_sell = tuple(quote for quote in fresh if quote.rate.sell == low)

        return BankBoard(currency=currency, quotes=tuple(quotes), best_buy=best_buy, best_sell=best_sell)
