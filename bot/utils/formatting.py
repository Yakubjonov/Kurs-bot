"""Sonlarni va valyutalarni foydalanuvchiga chiroyli ko'rsatish."""

from decimal import ROUND_HALF_UP, Decimal

CURRENCY_SIGNS = {"UZS": "so'm", "USD": "$", "EUR": "€", "RUB": "₽"}
CURRENCY_FLAGS = {"UZS": "🇺🇿", "USD": "🇺🇸", "EUR": "🇪🇺", "RUB": "🇷🇺"}


def format_number(value: Decimal, decimals: int = 2) -> str:
    """Sonni o'zbekcha ko'rinishga keltiradi.

    Minglar bo'sh joy bilan, kasr qismi vergul bilan ajratiladi:
        format_number(Decimal("12147.71"))  -> "12 147,71"
        format_number(Decimal("1500"), 0)   -> "1 500"
    """
    step = Decimal(1).scaleb(-decimals)  # decimals=2 bo'lsa: 0.01
    rounded = value.quantize(step, rounding=ROUND_HALF_UP)
    text = f"{rounded:,.{decimals}f}"  # "12,147.71"
    return text.replace(",", " ").replace(".", ",")


def format_amount(value: Decimal) -> str:
    """Summani ko'rsatadi: butun bo'lsa kasrsiz, aks holda 2 xona bilan.

        format_amount(Decimal("100000"))  -> "100 000"
        format_amount(Decimal("1500.5"))  -> "1 500,50"
    """
    rounded = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if rounded == rounded.to_integral_value():
        return format_number(rounded, 0)
    return format_number(rounded, 2)
