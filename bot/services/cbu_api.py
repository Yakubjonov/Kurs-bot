"""O'zbekiston Markaziy banki (cbu.uz) API'sidan valyuta kurslarini olish.

Botsiz sinash:  python -m bot.services.cbu_api
"""

import asyncio
import logging
import time
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

import aiohttp

logger = logging.getLogger(__name__)

CBU_URL = "https://cbu.uz/uz/arkhiv-kursov-valyut/json/"

# Bot ko'rsatadigan valyutalar (shu tartibda)
CURRENCIES = ("USD", "EUR", "RUB")

# Server User-Agent'ga qaraydi, shuning uchun bot o'zini aniq tanishtiradi
HEADERS = {"User-Agent": "KursBot/1.0", "Accept": "application/json"}
TIMEOUT = aiohttp.ClientTimeout(total=8)

# Kurslar kuniga bir marta yangilanadi: 10 daqiqa xotirada saqlaymiz
CACHE_SECONDS = 10 * 60

# Sayt ishlamasa, shu muddatdan yangi bo'lgan oxirgi kurslar ishlatiladi
STALE_LIMIT_SECONDS = 24 * 60 * 60

# Birinchi urinish muvaffaqiyatsiz bo'lsa, shuncha kutib qayta urinamiz
RETRY_DELAY_SECONDS = 1.0


class CbuApiError(Exception):
    """Markaziy bank saytidan kurslarni olib bo'lmadi."""


@dataclass(frozen=True)
class Rate:
    """Bitta valyutaning kursi."""

    code: str        # "USD"
    name: str        # "AQSH dollari"
    nominal: int     # kurs nechta birlik uchun berilgan (odatda 1)
    rate: Decimal    # nominal birlikning narxi, so'mda
    diff: Decimal    # kechagiga nisbatan o'zgarish, so'mda
    date: date       # kurs sanasi

    @property
    def per_unit(self) -> Decimal:
        """1 birlik valyutaning narxi, so'mda."""
        return self.rate / self.nominal

    @property
    def diff_per_unit(self) -> Decimal:
        """1 birlik uchun kechagiga nisbatan o'zgarish."""
        return self.diff / self.nominal


_cache: tuple[float, dict[str, Rate]] | None = None


def _parse_rate(item: dict) -> Rate:
    """API'dan kelgan bitta yozuvni Rate obyektiga aylantiradi."""
    try:
        return Rate(
            code=item["Ccy"],
            name=item["CcyNm_UZ"],
            nominal=int(item["Nominal"]),
            rate=Decimal(item["Rate"]),
            diff=Decimal(item["Diff"]),
            date=datetime.strptime(item["Date"], "%d.%m.%Y").date(),
        )
    except (KeyError, ValueError, TypeError, InvalidOperation) as error:
        raise CbuApiError(f"Kutilmagan ma'lumot: {item!r}") from error


async def _download() -> list[dict]:
    """cbu.uz dan barcha valyutalar ro'yxatini yuklab oladi."""
    try:
        async with aiohttp.ClientSession(timeout=TIMEOUT, headers=HEADERS) as session:
            async with session.get(CBU_URL) as response:
                response.raise_for_status()
                data = await response.json(content_type=None)
    except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as error:
        raise CbuApiError(f"cbu.uz ga so'rov muvaffaqiyatsiz: {error!r}") from error

    if not isinstance(data, list):
        raise CbuApiError("cbu.uz kutilmagan formatda javob berdi")
    return data


async def _fetch_fresh() -> dict[str, Rate]:
    """Saytdan yangi kurslarni oladi; yuklab olish xatosida 1 marta qayta urinadi."""
    try:
        data = await _download()
    except CbuApiError as error:
        logger.warning("cbu.uz: 1-urinish muvaffaqiyatsiz (%s), qayta urinilmoqda", error)
        await asyncio.sleep(RETRY_DELAY_SECONDS)
        data = await _download()

    by_code = {item.get("Ccy"): item for item in data if isinstance(item, dict)}

    missing = [code for code in CURRENCIES if code not in by_code]
    if missing:
        raise CbuApiError(f"Javobda valyutalar yo'q: {', '.join(missing)}")

    return {code: _parse_rate(by_code[code]) for code in CURRENCIES}


async def fetch_rates() -> dict[str, Rate]:
    """USD, EUR va RUB kurslarini qaytaradi: {"USD": Rate, ...}.

    - Natija 10 daqiqa xotirada saqlanadi.
    - Sayt ishlamasa, 24 soatdan yangi bo'lgan oxirgi kurslar qaytariladi.
    - Ular ham bo'lmasa, CbuApiError chiqadi.
    """
    global _cache

    age = time.monotonic() - _cache[0] if _cache is not None else None
    if _cache is not None and age < CACHE_SECONDS:
        return _cache[1]

    try:
        rates = await _fetch_fresh()
    except CbuApiError:
        if _cache is not None and age < STALE_LIMIT_SECONDS:
            logger.warning(
                "cbu.uz ishlamayapti, %d daqiqa oldingi kurslar ishlatildi",
                age // 60,
                exc_info=True,
            )
            return _cache[1]
        raise

    _cache = (time.monotonic(), rates)
    logger.info("Kurslar yangilandi (%s)", rates["USD"].date.strftime("%d.%m.%Y"))
    return rates


def cached_rates() -> dict[str, Rate] | None:
    """Xotiradagi oxirgi kurslar (internetga murojaat qilmaydi) yoki None.

    24 soatdan eski kesh hisobga olinmaydi. Keshni fetch_rates() to'ldiradi: "Kurslar"
    tugmasi va bank kurslari fon vazifasi (har 30 daqiqada, is_sane uchun).
    """
    if _cache is None or time.monotonic() - _cache[0] >= STALE_LIMIT_SECONDS:
        return None
    return _cache[1]


if __name__ == "__main__":
    async def _demo() -> None:
        rates = await fetch_rates()
        for rate in rates.values():
            print(f"{rate.date:%d.%m.%Y}  1 {rate.code} = {rate.per_unit} so'm  "
                  f"(o'zgarish: {rate.diff_per_unit:+}, nominal: {rate.nominal})")

    asyncio.run(_demo())
