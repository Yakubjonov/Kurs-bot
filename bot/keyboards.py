"""Bot tugmalari (klaviaturalar)."""

from decimal import Decimal

from aiogram.filters.callback_data import CallbackData
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

from bot.utils.formatting import CURRENCY_SIGNS, format_amount

# Tugma matnlari. Handler'lar ham shu o'zgaruvchilardan foydalanadi,
# shuning uchun matnni faqat shu yerda o'zgartirish kifoya.
BTN_RATES = "💵 Kurslar"
BTN_CONVERT = "🔄 Hisoblash"
BTN_HELP = "ℹ️ Yordam"


def main_menu() -> ReplyKeyboardMarkup:
    """Asosiy menyu: ekran pastidagi doimiy tugmalar."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_RATES), KeyboardButton(text=BTN_CONVERT)],
            [KeyboardButton(text=BTN_HELP)],
        ],
        resize_keyboard=True,
        input_field_placeholder="Summa yozing, masalan: 100 000 yoki 50 $",
    )


class AmountChoice(CallbackData, prefix="amt"):
    """Noaniq summa tugmasining yashirin ma'lumoti: "amt:100000.00:UZS:USD"."""

    amount: str       # Decimal matn ko'rinishida
    currency: str     # berilgan valyuta: "UZS", "USD", "EUR"
    target: str = ""  # so'ralgan valyuta ("necha dollar"); bo'sh: so'ralmagan


def amount_choice_menu(amount: Decimal, target: str | None = None) -> InlineKeyboardMarkup:
    """Valyutasiz kichik son uchun tanlov: 100 000 so'm · 100 $ · 100 € · 100 so'm.

    So'ralgan valyutaning o'zi ro'yxatdan chiqariladi ("100 $ necha dollar" ma'nosiz).
    """
    amount = amount.quantize(Decimal("0.01"))
    options = [
        (amount * 1000, "UZS"),
        (amount, "USD"),
        (amount, "EUR"),
        (amount, "UZS"),
    ]
    buttons = [
        InlineKeyboardButton(
            text=f"{format_amount(value)} {CURRENCY_SIGNS[currency]}",
            callback_data=AmountChoice(
                amount=str(value), currency=currency, target=target or ""
            ).pack(),
        )
        for value, currency in options
        if currency != target
    ]
    rows = [row for row in (buttons[:2], buttons[2:]) if row]  # bo'sh qator bo'lmasin
    return InlineKeyboardMarkup(inline_keyboard=rows)
