"""Yordam: "ℹ️ Yordam" tugmasi va /help buyrug'i."""

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from bot.filters import MenuButton
from bot.i18n import DEFAULT_LANGUAGE, t
from bot.keyboards import main_menu

router = Router(name="help")


def help_text(lang: str = DEFAULT_LANGUAGE) -> str:
    """Yordam matni; ichida tugmalar nomi aynan menyudagidek (shu tilda)."""
    return t(
        lang,
        "help.text",
        rates=t(lang, "menu.rates"),
        banks=t(lang, "menu.banks"),
        convert=t(lang, "menu.convert"),
        language=t(lang, "menu.language"),
    )


@router.message(Command("help"))
@router.message(MenuButton("help"))
async def show_help(message: Message, lang: str = DEFAULT_LANGUAGE) -> None:
    """Bot qanday ishlashini tushuntiradi."""
    await message.answer(help_text(lang), reply_markup=main_menu(lang))
