"""/start buyrug'iga javob beruvchi handler."""

from aiogram import Router, html
from aiogram.filters import CommandStart
from aiogram.types import Message

from bot.i18n import t
from bot.keyboards import language_menu, language_prompt, main_menu

router = Router(name="start")


async def send_greeting(message: Message, lang: str, name: str) -> None:
    """Salom va asosiy menyu (til tanlangandan keyin ham ishlatiladi)."""
    await message.answer(
        t(lang, "start.greeting", name=html.bold(html.quote(name))),
        reply_markup=main_menu(lang),
    )


@router.message(CommandStart())
async def cmd_start(message: Message, lang: str, lang_chosen: bool) -> None:
    """Birinchi marta: til so'raydi. Keyin: tanlangan tilda kutib oladi."""
    if not lang_chosen:
        await message.answer(language_prompt(), reply_markup=language_menu())
        return

    name = message.from_user.first_name if message.from_user else "🙂"
    await send_greeting(message, lang, name)
