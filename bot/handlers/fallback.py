"""Boshqa hech bir handler javob bermagan xabarlar va tugmalar.

Bu router ro'yxatda ENG OXIRIDA turishi kerak.
"""

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from bot.keyboards import main_menu

router = Router(name="fallback")

UNKNOWN_COMMAND_TEXT = "🤷 Bunday buyruq yo'q. Yordam uchun: /help"
NOT_TEXT_TEXT = (
    "Men faqat matnni tushunaman 🙂\n"
    "Summani yozing, masalan: <code>100 000</code> yoki <code>50 $</code>"
)
OLD_BUTTON_TEXT = "Bu tugma eskirgan. Summani qaytadan yozing."


@router.message(F.text.startswith("/"))
async def unknown_command(message: Message) -> None:
    await message.answer(UNKNOWN_COMMAND_TEXT, reply_markup=main_menu())


@router.message()
async def not_text(message: Message) -> None:
    """Stiker, rasm, ovozli xabar va hokazo."""
    await message.answer(NOT_TEXT_TEXT, reply_markup=main_menu())


@router.callback_query()
async def old_button(callback: CallbackQuery) -> None:
    """Eski formatdagi yoki notanish inline tugma."""
    await callback.answer(OLD_BUTTON_TEXT, show_alert=True)
