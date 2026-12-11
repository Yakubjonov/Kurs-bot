"""Yordam: "ℹ️ Yordam" tugmasi va /help buyrug'i."""

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

from bot.keyboards import BTN_CONVERT, BTN_HELP, BTN_RATES, main_menu

router = Router(name="help")

HELP_TEXT = (
    "<b>ℹ️ Yordam</b>\n\n"
    f"<b>{BTN_RATES}</b> — Markaziy bankning bugungi USD, EUR va RUB kurslari.\n\n"
    f"<b>{BTN_CONVERT}</b> — summani hisoblash. Shunchaki summani yozing:\n"
    "• <code>100 000</code> — so'mni dollar, yevro va rublga\n"
    "• <code>100 $</code> yoki <code>50 евро</code> — valyutani so'mga\n\n"
    "Kurslar manbai: O'zbekiston Respublikasi Markaziy banki (cbu.uz)."
)


@router.message(Command("help"))
@router.message(F.text == BTN_HELP)
async def show_help(message: Message) -> None:
    """Bot qanday ishlashini tushuntiradi."""
    await message.answer(HELP_TEXT, reply_markup=main_menu())
