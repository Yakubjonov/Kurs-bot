"""Sonlarni foydalanuvchiga chiroyli ko'rsatish."""

from decimal import ROUND_HALF_UP, Decimal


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
