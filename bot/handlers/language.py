"""Tilni tanlash: /til, /language, "🌐 Til" tugmasi va til tugmalari."""

import logging

from aiogram import Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from bot.db.users import UserRepository
from bot.filters import MenuButton
from bot.handlers.start import send_greeting
from bot.i18n import LANGUAGES, t
from bot.keyboards import LanguageChoice, language_menu, language_prompt, main_menu

logger = logging.getLogger(__name__)
router = Router(name="language")


@router.message(Command("til", "language"))
@router.message(MenuButton("language"))
async def ask_language(message: Message) -> None:
    """Til tugmalarini ko'rsatadi."""
    await message.answer(language_prompt(), reply_markup=language_menu())


@router.callback_query(LanguageChoice.filter())
async def on_language_choice(
    callback: CallbackQuery,
    callback_data: LanguageChoice,
    users: UserRepository,
    lang: str,
    lang_chosen: bool,
) -> None:
    """Tanlangan tilni saqlaydi va shu tilda javob beradi."""
    code = callback_data.code
    if code not in LANGUAGES or not isinstance(callback.message, Message):
        # Soxta ma'lumot yoki juda eski xabar (Telegram uni endi bermaydi)
        await callback.answer(t(lang, "common.old_button"), show_alert=True)
        return

    await users.set_language(callback.from_user.id, code)
    await callback.answer()

    # Til so'rovi endi kerak emas: o'chiramiz (eski bo'lsa, o'chmasligi mumkin)
    try:
        await callback.message.delete()
    except TelegramBadRequest as error:
        logger.debug("Til so'rovini o'chirib bo'lmadi: %s", error)

    if lang_chosen:
        await callback.message.answer(
            t(code, "language.changed", name=t(code, "language.name")),
            reply_markup=main_menu(code),  # menyu darhol yangi tilda
        )
    else:
        # Birinchi marta (/start dan keyin): darhol kutib olamiz
        await send_greeting(callback.message, code, callback.from_user.first_name)
