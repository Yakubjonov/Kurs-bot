"""Banklarning "ochiq ma'lumot" JSON'i (G1..G5 formati): Poytaxt, Mikrokreditbank, ...

Format (11.0 da o'rganilgan), bitta qator:
    {"G1": "12.12.2026 09:00:00", "G2": "BANK", "G3": "USD", "G4": "12120", "G5": "12230"}
    G1 sana (Toshkent vaqti), G2 kanal (BANK = kassa, APP = ilova, ATM = bankomat, ...),
    G3 valyuta, G4 sotib olish, G5 sotish (so'mda, matn). Bo'sh qiymat: "" yoki "-".

Botsiz sinash (haqiqiy sayt bilan):  python -m bot.services.banks.open_data
"""

import asyncio
import logging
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

HEADERS = {"User-Agent": "KursBot/1.0", "Accept": "application/json"}
TIMEOUT = aiohttp.ClientTimeout(total=8)

CASH_CHANNEL = "BANK"                 # faqat kassa kursi
DATE_FORMAT = "%d.%m.%Y %H:%M:%S"     # G1: "12.12.2026 09:00:00"
FIELDS = ("G1", "G2", "G3", "G4", "G5")


class OpenDataError(Exception):
    """Ochiq ma'lumotni olib yoki o'qib bo'lmadi (sabab matnda)."""


def _amount(value: object) -> Decimal | None:
    """ "12 120" -> Decimal("12120"); bo'sh, "-" yoki son emas -> None."""
    text = str(value).replace("\xa0", "").replace(" ", "").replace(",", ".").strip()
    if text in ("", "-"):
        return None
    try:
        return Decimal(text)
    except InvalidOperation:
        return None


def parse_open_data(data: object) -> tuple[BankRate, ...]:
    """JSON'dan kassa kurslarini ajratib oladi (internet ishlatmaydi).

    - faqat G2 == "BANK" va USD/EUR/RUB;
    - qiymati bo'sh yoki noto'g'ri valyuta o'tkazib yuboriladi;
    - bitta valyuta bir necha marta kelsa, eng yangi vaqtdagisi olinadi;
    - format o'zgargan bo'lsa yoki kassa kursi umuman bo'lmasa: OpenDataError.
    """
    if not isinstance(data, list):
        raise OpenDataError(f"kutilmagan format: ro'yxat o'rniga {type(data).__name__}")

    rows = [row for row in data if isinstance(row, dict) and all(f in row for f in FIELDS)]
    if not rows:
        raise OpenDataError("kutilmagan format: G1..G5 maydonli qator topilmadi")

    found: dict[str, BankRate] = {}
    for row in rows:
        currency = str(row["G3"]).strip().upper()
        if str(row["G2"]).strip().upper() != CASH_CHANNEL or currency not in CURRENCIES:
            continue
        buy, sell = _amount(row["G4"]), _amount(row["G5"])
        if buy is None or sell is None:
            logger.debug("Ochiq ma'lumot: %s qiymati bo'sh, o'tkazib yuborildi: %r", currency, row)
            continue
        try:
            updated_at = datetime.strptime(str(row["G1"]).strip(), DATE_FORMAT).replace(tzinfo=TASHKENT)
        except ValueError:
            logger.debug("Ochiq ma'lumot: sana noto'g'ri, o'tkazib yuborildi: %r", row)
            continue

        rate = BankRate(currency=currency, buy=buy, sell=sell, updated_at=updated_at)
        previous = found.get(currency)
        if previous is None or rate.updated_at > previous.updated_at:
            found[currency] = rate

    if not found:
        raise OpenDataError("javobda USD, EUR yoki RUB kassa kursi yo'q")
    return tuple(found[code] for code in CURRENCIES if code in found)


async def _download(url: str) -> object:
    """JSON'ni yuklab oladi; har qanday tarmoq yoki format xatosi -> OpenDataError."""
    try:
        async with aiohttp.ClientSession(timeout=TIMEOUT, headers=HEADERS) as session:
            async with session.get(url) as response:
                if response.status != 200:
                    raise OpenDataError(f"sayt HTTP {response.status} qaytardi")
                return await response.json(content_type=None)
    except asyncio.TimeoutError as error:
        raise OpenDataError(f"sayt {TIMEOUT.total:g} soniyada javob bermadi") from error
    except aiohttp.ClientError as error:
        raise OpenDataError(f"saytga ulanib bo'lmadi: {error.__class__.__name__}") from error
    except ValueError as error:  # json.JSONDecodeError ham ValueError
        raise OpenDataError("javob JSON emas") from error


class OpenDataProvider:
    """Ochiq ma'lumot JSON'idagi banklar uchun provayder (BankProvider interfeysi)."""

    async def fetch(self, banks: list[BankSource]) -> list[BankResult]:
        """Har bir bank alohida saytda: hammasi parallel so'raladi. Tartib saqlanadi."""
        return list(await asyncio.gather(*(self._fetch_one(bank) for bank in banks)))

    async def _fetch_one(self, bank: BankSource) -> BankResult:
        try:
            rates = parse_open_data(await _download(bank.url))
        except OpenDataError as error:
            logger.warning("%s: kurslarni olib bo'lmadi: %s", bank.name, error)
            return BankResult(bank=bank, error=str(error))
        except Exception as error:  # noqa: BLE001 - bitta bank butun botni yiqitmasin
            logger.exception("%s: kutilmagan xato", bank.name)
            return BankResult(bank=bank, error=f"kutilmagan xato: {error.__class__.__name__}")
        return BankResult(bank=bank, rates=rates)


if __name__ == "__main__":
    from bot.services.banks.base import OPEN_DATA, sanity_problem
    from bot.services.banks.sources import BANKS
    from bot.services.cbu_api import CbuApiError, fetch_rates

    async def _demo() -> None:
        try:
            cbu = {code: rate.per_unit for code, rate in (await fetch_rates()).items()}
        except CbuApiError as error:
            print(f"CBU kursi olinmadi ({error}); CBU bilan solishtirish o'tkazib yuboriladi\n")
            cbu = {}

        banks = [bank for bank in BANKS if bank.provider == OPEN_DATA]
        for result in await OpenDataProvider().fetch(banks):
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

    logging.basicConfig(level=logging.WARNING)
    asyncio.run(_demo())
