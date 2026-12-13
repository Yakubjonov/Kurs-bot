"""bank.uz: bank sahifasidagi kurs jadvali (HTML). Hozir: NBU, Hamkorbank.

Sahifa (https://bank.uz/currency/bank/<bank>) tuzilmasi, 11.4 da o'rganilgan:
    <div class="table-kurs"> ... bankning o'z kurslari, har bir valyuta: <div class="row">
        Код (USD) · Единиц (1) · Валюта · Покупка (12 150) · Продажа (12 240)
        · Время обновления (<span class="green-date"> 13.12.2026 14:31 </span>)
    keyin: bank haqida ma'lumot va BOSHQA banklarning "eng yaxshi kurslari" (o'qilmaydi).

Shartlar (bank.uz /terms/ va robots.txt, 11.0): notijorat foydalanish, javobda bank.uz'ga
havola, so'rovlar orasida kamida 3 soniya (Crawl-delay: 3).

Botsiz sinash (haqiqiy sayt bilan):  python -m bot.services.banks.bankuz
"""

import asyncio
import html as html_lib
import logging
import re
import time
from collections.abc import Awaitable, Callable
from datetime import datetime
from decimal import Decimal, InvalidOperation

import aiohttp

from bot.services.banks.base import (
    CURRENCIES,
    TASHKENT,
    BankRate,
    BankResult,
    BankSource,
)

logger = logging.getLogger(__name__)

HEADERS = {"User-Agent": "KursBot/1.0", "Accept": "text/html"}
TIMEOUT = aiohttp.ClientTimeout(total=8)

CRAWL_DELAY_SECONDS = 3.0             # bank.uz robots.txt: Crawl-delay: 3
TIME_FORMAT = "%d.%m.%Y %H:%M"         # "13.12.2026 14:31"

# To'liq teg qidiriladi: izoh yoki skript ichidagi 'class="table-kurs"' matni hisobga olinmaydi
TABLE_START = '<div class="table-kurs">'
# Jadvaldan keyin keladigan bloklar: jadval shulardan birida tugaydi
TABLE_END_MARKERS = ('class="bank-contacts"', 'class="tab-content"')
ROW_SPLIT = re.compile(r'<div class="row">')
CODE = re.compile(r">\s*([A-Z]{3})\s*<")


class BankUzError(Exception):
    """bank.uz sahifasini olib yoki o'qib bo'lmadi (sabab matnda)."""


def _cell(row: str, label: str) -> str | None:
    """Qatordagi ustun qiymati: '<span ...> Покупка</span><span ...>  12 150 </span>'."""
    match = re.search(rf">\s*{label}\s*</span>\s*<span[^>]*>([^<]*)</span>", row)
    return html_lib.unescape(match.group(1)).strip() if match else None


def _amount(text: str | None) -> Decimal | None:
    """ "12 150" -> Decimal("12150"); bo'sh, "-" yoki son emas -> None."""
    if text is None:
        return None
    text = text.replace("\xa0", "").replace(" ", "").replace(",", ".").strip()
    if text in ("", "-"):
        return None
    try:
        return Decimal(text)
    except InvalidOperation:
        return None


def _table(page: str) -> str:
    """Sahifadagi BIRINCHI kurs jadvali (bankning o'zi). Boshqa banklar ro'yxati kirmaydi."""
    start = page.find(TABLE_START)
    if start == -1:
        raise BankUzError("sahifada kurs jadvali topilmadi (sayt dizayni o'zgargan bo'lishi mumkin)")
    ends = [i for marker in TABLE_END_MARKERS if (i := page.find(marker, start)) != -1]
    return page[start:min(ends)] if ends else page[start:]


def parse_bankuz(page: str) -> tuple[BankRate, ...]:
    """bank.uz bank sahifasidan USD, EUR, RUB kurslarini oladi (internet ishlatmaydi).

    - faqat bankning o'z jadvali ("eng yaxshi kurslar"dagi boshqa banklar emas);
    - "Единиц" 1 dan katta bo'lsa, kurs 1 birlikka bo'linadi;
    - qiymati bo'sh, son emas yoki vaqti noto'g'ri valyuta o'tkazib yuboriladi;
    - jadval yo'q yoki unda kerakli valyuta yo'q: BankUzError.
    """
    table = _table(page)
    found: dict[str, BankRate] = {}

    for row in ROW_SPLIT.split(table)[1:]:
        code_match = CODE.search(row)
        if code_match is None:          # sarlavha qatori: "Код · Единиц · ..."
            continue
        currency = code_match.group(1)
        if currency not in CURRENCIES or currency in found:
            continue

        buy, sell = _amount(_cell(row, "Покупка")), _amount(_cell(row, "Продажа"))
        units = _amount(_cell(row, "Единиц")) or Decimal(1)
        when = re.search(r'class="green-date">([^<]*)<', row)
        if buy is None or sell is None or when is None or units <= 0:
            logger.debug("bank.uz: %s qatori to'liq emas, o'tkazib yuborildi", currency)
            continue
        try:
            updated_at = datetime.strptime(when.group(1).strip(), TIME_FORMAT).replace(tzinfo=TASHKENT)
        except ValueError:
            logger.debug("bank.uz: %s vaqti noto'g'ri: %r", currency, when.group(1))
            continue

        found[currency] = BankRate(
            currency=currency, buy=buy / units, sell=sell / units, updated_at=updated_at
        )

    if not found:
        raise BankUzError("kurs jadvalida USD, EUR yoki RUB topilmadi")
    return tuple(found[code] for code in CURRENCIES if code in found)


async def _download(url: str) -> str:
    """Sahifani yuklab oladi; har qanday tarmoq xatosi -> BankUzError."""
    try:
        async with aiohttp.ClientSession(timeout=TIMEOUT, headers=HEADERS) as session:
            async with session.get(url) as response:
                if response.status != 200:
                    raise BankUzError(f"sayt HTTP {response.status} qaytardi")
                return await response.text()
    except asyncio.TimeoutError as error:
        raise BankUzError(f"sayt {TIMEOUT.total:g} soniyada javob bermadi") from error
    except aiohttp.ClientError as error:
        raise BankUzError(f"saytga ulanib bo'lmadi: {error.__class__.__name__}") from error
    except UnicodeDecodeError as error:
        raise BankUzError("sahifani o'qib bo'lmadi (kodlash xatosi)") from error


class BankUzProvider:
    """bank.uz dagi banklar uchun provayder (BankProvider interfeysi).

    So'rovlar KETMA-KET yuboriladi: har biridan oldin oldingi so'rov tugaganidan beri
    kamida `delay` soniya o'tishi kutiladi (xato bergan so'rov ham hisobga olinadi).
    Bot bitta nusxadan foydalanadi, shuning uchun qoida fetch() chaqiruvlari orasida ham ishlaydi.
    """

    def __init__(
        self,
        delay: float = CRAWL_DELAY_SECONDS,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        self.delay = delay
        self._clock = clock
        self._sleep = sleep
        self._last_request_end: float | None = None
        self._lock = asyncio.Lock()  # ehtiyot uchun: ikki fetch bir vaqtda bo'lsa ham navbat

    async def fetch(self, banks: list[BankSource]) -> list[BankResult]:
        async with self._lock:
            return [await self._fetch_one(bank) for bank in banks]

    async def _wait_turn(self) -> None:
        if self._last_request_end is None:
            return
        remaining = self.delay - (self._clock() - self._last_request_end)
        if remaining > 0:
            await self._sleep(remaining)

    async def _fetch_one(self, bank: BankSource) -> BankResult:
        await self._wait_turn()
        try:
            page = await _download(bank.url)
        except BankUzError as error:
            logger.warning("%s: kurslarni olib bo'lmadi: %s", bank.name, error)
            return BankResult(bank=bank, error=str(error))
        except Exception as error:  # noqa: BLE001 - bitta bank butun botni yiqitmasin
            logger.exception("%s: kutilmagan xato", bank.name)
            return BankResult(bank=bank, error=f"kutilmagan xato: {error.__class__.__name__}")
        finally:
            self._last_request_end = self._clock()

        try:
            rates = parse_bankuz(page)
        except BankUzError as error:
            logger.warning("%s: sahifani o'qib bo'lmadi: %s", bank.name, error)
            return BankResult(bank=bank, error=str(error))
        except Exception as error:  # noqa: BLE001
            logger.exception("%s: kutilmagan xato", bank.name)
            return BankResult(bank=bank, error=f"kutilmagan xato: {error.__class__.__name__}")
        return BankResult(bank=bank, rates=rates)


if __name__ == "__main__":
    from bot.services.banks.base import BANKUZ, sanity_problem
    from bot.services.banks.sources import BANKS
    from bot.services.cbu_api import CbuApiError, fetch_rates

    async def _demo() -> None:
        try:
            cbu = {code: rate.per_unit for code, rate in (await fetch_rates()).items()}
        except CbuApiError as error:
            print(f"CBU kursi olinmadi ({error}); CBU bilan solishtirish o'tkazib yuboriladi\n")
            cbu = {}

        banks = [bank for bank in BANKS if bank.provider == BANKUZ]
        started = time.monotonic()
        for result in await BankUzProvider().fetch(banks):
            print(f"{result.bank.name}  ({result.bank.url})")
            if result.error:
                print(f"  XATO: {result.error}\n")
                continue
            for rate in result.rates:
                problem = sanity_problem(rate, cbu.get(rate.currency))
                print(f"  {rate.currency}  sotib olish {rate.buy:>7}  sotish {rate.sell:>7}  "
                      f"yangilangan {rate.updated_at:%d.%m.%Y %H:%M}  "
                      f"CBU {cbu.get(rate.currency, '-')}  "
                      f"tekshiruv: {'OK' if problem is None else 'RAD ETILADI — ' + problem}")
            print()
        print(f"{len(banks)} ta sahifa {time.monotonic() - started:.1f} soniyada olindi "
              f"(so'rovlar orasida kamida {CRAWL_DELAY_SECONDS:g} s)")

    logging.basicConfig(level=logging.WARNING)
    asyncio.run(_demo())
