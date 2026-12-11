"""Boshqa hech bir handler javob bermagan xabarlar va tugmalar.

Bu router ro'yxatda ENG OXIRIDA turishi kerak.
"""

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from bot.i18n import DEFAULT_LANGUAGE, t
from bot.keyboards import main_menu

router = Router(name="fallback")


@router.message(F.text.startswith("/"))
async def unknown_command(message: Message, lang: str = DEFAULT_LANGUAGE) -> None:
    await message.answer(t(lang, "fallback.unknown_command"), reply_markup=main_menu(lang))


@router.message()
async def not_text(message: Message, lang: str = DEFAULT_LANGUAGE) -> None:
    """Stiker, rasm, ovozli xabar va hokazo."""
    await message.answer(t(lang, "fallback.not_text"), reply_markup=main_menu(lang))


@router.callback_query()
async def old_button(callback: CallbackQuery, lang: str = DEFAULT_LANGUAGE) -> None:
    """Eski formatdagi yoki notanish inline tugma."""
    await callback.answer(t(lang, "common.old_button"), show_alert=True)
