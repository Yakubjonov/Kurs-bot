"""Bank kurslari: umumiy turlar, provayder interfeysi va tekshiruvlar.

Provayder: kurslarni bir turdagi manbadan oladigan klass (masalan, bank.uz HTML sahifasi
yoki banklarning "ochiq ma'lumot" JSON'i). Hamma provayderlar bir xil interfeysga ega
(BankProvider), shuning uchun xizmat ma'lumot qayerdan kelayotganini bilmaydi.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from enum import Enum
from typing import Protocol, runtime_checkable

from bot.services.cbu_api import CURRENCIES  # noqa: F401 - provayderlar shu yerdan oladi

# O'zbekistonda yozgi vaqt yo'q: doim UTC+5 (Windows'da tzdata paketi kerak emas)
TASHKENT = timezone(timedelta(hours=5))

# Provayder nomlari (sources.py dagi BankSource.provider shulardan biri bo'ladi)
BANKUZ = "bankuz"
OPEN_DATA = "open_data"
PROVIDERS = (BANKUZ, OPEN_DATA)

# Mantiqiy tekshiruv chegaralari. Maqsad: faqat ANIQ xatolarni ushlash (yo'qolgan nol,
# almashgan ustunlar, absurd raqam), bank kursi foydali yoki yo'qligini baholash emas.
# Shuning uchun chegaralar keng: masalan, Poytaxt RUB 110 / 170 (11.3) to'g'ri kurs.
MAX_SELL_TO_BUY = Decimal("2")        # sotish kursi sotib olish kursidan ko'pi bilan 2 baravar
MAX_CBU_DEVIATION = Decimal("0.35")   # Markaziy bank kursidan ko'pi bilan ±35%

# Eskirganlik chegaralari (bankning o'z yangilangan vaqtidan hisoblanadi)
STALE_AFTER = timedelta(hours=24)     # undan eski: ⚠️ va sana bilan
EXPIRE_AFTER = timedelta(days=3)      # undan eski: ko'rsatilmaydi


@dataclass(frozen=True)
class BankSource:
    """Sozlamadagi bitta bank: qaysi provayder, qaysi manzildan oladi."""

    code: str       # "hamkorbank" (bazadagi kalit)
    name: str       # "Hamkorbank" (ekranda; brend nomi, tarjima qilinmaydi)
    provider: str   # BANKUZ | OPEN_DATA
    url: str        # kurslar olinadigan manzil


@dataclass(frozen=True)
class BankRate:
    """Bankning bitta valyuta bo'yicha kassa kursi."""

    currency: str          # "USD"
    buy: Decimal           # bank sotib oladi (siz valyutani sotasiz), so'mda
    sell: Decimal          # bank sotadi (siz valyutani sotib olasiz), so'mda
    updated_at: datetime   # BANKNING o'z yangilangan vaqti (vaqt mintaqasi bilan)


@dataclass(frozen=True)
class BankResult:
    """Bitta bank bo'yicha provayder natijasi.

    Provayder bitta bank uchun xato chiqarmaydi: kurslar o'rniga `error` qaytaradi.
    Shunda bitta bank ishlamasa ham, qolganlari ko'rinaveradi.
    """

    bank: BankSource
    rates: tuple[BankRate, ...] = ()
    error: str | None = None   # None: muvaffaqiyatli


@runtime_checkable
class BankProvider(Protocol):
    """Provayder interfeysi: banklar ro'yxati kiradi, har biri uchun natija chiqadi."""

    async def fetch(self, banks: list[BankSource]) -> list[BankResult]:
        ...


def sanity_problem(rate: BankRate, cbu_rate: Decimal | None) -> str | None:
    """Kursdagi muammoni qaytaradi (log uchun matn) yoki None, agar kurs to'g'ri bo'lsa.

    Shartlar:
    1. buy > 0 va sell > 0;
    2. sell >= buy (bank arzonroq sotib, qimmatroq sotib olmaydi);
    3. sell <= buy * MAX_SELL_TO_BUY (2);
    4. buy ham, sell ham Markaziy bank kursidan ±MAX_CBU_DEVIATION (±35%) ichida.
       `cbu_rate` None bo'lsa (CBU kursi olinmagan), bu shart tekshirilmaydi.
    """
    buy, sell = rate.buy, rate.sell
    if buy <= 0 or sell <= 0:
        return f"{rate.currency}: kurs musbat emas ({buy} / {sell})"
    if sell < buy:
        return f"{rate.currency}: sotish sotib olishdan kichik ({buy} / {sell})"
    if sell > buy * MAX_SELL_TO_BUY:
        return f"{rate.currency}: sotish sotib olishdan {MAX_SELL_TO_BUY} baravardan ko'p ({buy} / {sell})"
    if cbu_rate is not None:
        low = cbu_rate * (1 - MAX_CBU_DEVIATION)
        high = cbu_rate * (1 + MAX_CBU_DEVIATION)
        percent = f"{(MAX_CBU_DEVIATION * 100).normalize():f}"   # "35", "35.00" emas
        for label, value in (("sotib olish", buy), ("sotish", sell)):
            if not low <= value <= high:
                return f"{rate.currency}: {label} ({value}) CBU kursidan ({cbu_rate}) ±{percent}% dan ko'p farq qiladi"
    return None


def is_sane(rate: BankRate, cbu_rate: Decimal | None) -> bool:
    """Kurs mantiqiy tekshiruvdan o'tadimi (qarang: sanity_problem)."""
    return sanity_problem(rate, cbu_rate) is None


class Freshness(Enum):
    """Kurs qanchalik yangi."""

    FRESH = "fresh"       # 24 soatgacha: oddiy ko'rinishda
    STALE = "stale"       # 24 soatdan 3 kungacha: ⚠️ va to'liq sana bilan
    EXPIRED = "expired"   # 3 kundan eski: ko'rsatilmaydi


def freshness(updated_at: datetime, now: datetime) -> Freshness:
    """Bankning yangilangan vaqtiga qarab kurs holatini aniqlaydi.

    Ikkala vaqt ham vaqt mintaqasi bilan bo'lishi kerak (Toshkent yoki UTC: farqi yo'q).
    Kelajakdagi vaqt (soatlar farqi) yangi deb hisoblanadi.
    """
    age = now - updated_at
    if age <= STALE_AFTER:
        return Freshness.FRESH
    if age <= EXPIRE_AFTER:
        return Freshness.STALE
    return Freshness.EXPIRED
