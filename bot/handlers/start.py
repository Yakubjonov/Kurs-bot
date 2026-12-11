"""/start buyrug'iga javob beruvchi handler."""

from aiogram import Router, html
from aiogram.filters import CommandStart
from aiogram.types import Message

from bot.keyboards import main_menu

router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    """Foydalanuvchini kutib oladi va bot nima qila olishini aytadi."""
    name = message.from_user.first_name if message.from_user else "do'stim"

    await message.answer(
        f"Assalomu alaykum, {html.bold(html.quote(name))}! 👋\n\n"
        "Men O'zbekiston Markaziy banki kurslarini ko'rsatuvchi botman.\n\n"
        "Men nimalar qila olaman:\n"
        "💵 USD, EUR va RUB kurslarini ko'rsataman\n"
        "🔄 So'mni valyutaga va valyutani so'mga hisoblayman\n\n"
        "Quyidagi tugmalardan birini tanlang 👇",
        reply_markup=main_menu(),
    )
