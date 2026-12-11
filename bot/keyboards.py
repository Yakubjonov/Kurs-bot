"""Bot tugmalari (klaviaturalar)."""

from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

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
        input_field_placeholder="Tugmani tanlang 👇",
    )
