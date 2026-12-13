"""Sonlar, sanalar va valyutalarni foydalanuvchi tilida ko'rsatish."""

from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal

from bot.i18n import DEFAULT_LANGUAGE, t

# Bayroqlar tilga bog'liq emas; valyuta belgilari esa til faylida ([currency])
CURRENCY_FLAGS = {"UZS": "🇺🇿", "USD": "🇺🇸", "EUR": "🇪🇺", "RUB": "🇷🇺"}


def format_number(value: Decimal, decimals: int = 2, lang: str = DEFAULT_LANGUAGE) -> str:
    """Sonni til qoidasi bo'yicha ko'rsatadi.

        format_number(Decimal("12147.71"))             -> "12 147,71"
        format_number(Decimal("12147.71"), lang="en")  -> "12,147.71"
        format_number(Decimal("1500"), 0)              -> "1 500"
    """
    step = Decimal(1).scaleb(-decimals)  # decimals=2 bo'lsa: 0.01
    rounded = value.quantize(step, rounding=ROUND_HALF_UP)
    text = f"{rounded:,.{decimals}f}"  # Python ko'rinishi: "12,147.71"
    return (
        text.replace(",", "\0")  # vaqtincha belgi: ikki almashtirish to'qnashmasin
        .replace(".", t(lang, "format.decimal"))
        .replace("\0", t(lang, "format.thousands"))
    )


def format_amount(value: Decimal, lang: str = DEFAULT_LANGUAGE) -> str:
    """Summani ko'rsatadi: butun bo'lsa kasrsiz, aks holda 2 xona bilan.

        format_amount(Decimal("100000"))  -> "100 000"
        format_amount(Decimal("1500.5"))  -> "1 500,50"
    """
    rounded = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if rounded == rounded.to_integral_value():
        return format_number(rounded, 0, lang)
    return format_number(rounded, 2, lang)


def format_date(day: date, lang: str = DEFAULT_LANGUAGE) -> str:
    """Sanani til qoidasi bo'yicha ko'rsatadi: "11.12.2026" yoki "Dec 11, 2026"."""
    month_names = t(lang, "format.months").split()
    return t(
        lang,
        "format.date",
        day=day.day,
        month=day.month,
        year=day.year,
        month_name=month_names[day.month - 1],
    )


def format_time(moment: datetime, lang: str = DEFAULT_LANGUAGE) -> str:
    """Faqat soat: "14:31"."""
    return t(lang, "format.time", hour=moment.hour, minute=moment.minute)


def format_day_time(moment: datetime, lang: str = DEFAULT_LANGUAGE) -> str:
    """Sana va soat (yilsiz): "12.12 20:15" yoki "December 12, 20:15"."""
    month_names = t(lang, "format.months_long").split()
    return t(
        lang,
        "format.datetime",
        day=moment.day,
        month=moment.month,
        hour=moment.hour,
        minute=moment.minute,
        month_name=month_names[moment.month - 1],
    )


def currency_sign(code: str, lang: str = DEFAULT_LANGUAGE) -> str:
    """Valyuta belgisi: "UZS" -> "so'm" / "сўм" / "сум" / "UZS"; "USD" -> "$"."""
    return t(lang, f"currency.{code}")
