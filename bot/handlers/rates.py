"""Valyuta kurslari: "💵 Kurslar" tugmasi."""

import logging

from aiogram import F, Router
from aiogram.types import Message

from bot.keyboards import BTN_RATES
from bot.services.cbu_api import CbuApiError, Rate, fetch_rates
from bot.utils.formatting import format_number

logger = logging.getLogger(__name__)

router = Router(name="rates")

FLAGS = {"USD": "🇺🇸", "EUR": "🇪🇺", "RUB": "🇷🇺"}


def _format_diff(rate: Rate) -> str:
    """Kechagiga nisbatan o'zgarishni ko'rsatadi: ▲ +26,31 / ▼ -0,51."""
    diff = rate.diff_per_unit
    if diff > 0:
        return f"▲ +{format_number(diff)}"
    if diff < 0:
        return f"▼ -{format_number(-diff)}"
    return "o'zgarishsiz"


def format_rates(rates: dict[str, Rate]) -> str:
    """Kurslarni Telegram xabari ko'rinishiga keltiradi."""
    any_rate = next(iter(rates.values()))
    lines = [
        "<b>💱 Markaziy bank kurslari</b>",
        f"📅 {any_rate.date:%d.%m.%Y}",
        "",
    ]
    for rate in rates.values():
        flag = FLAGS.get(rate.code, "💱")
        lines.append(
            f"{flag} 1 {rate.code} = <b>{format_number(rate.per_unit)}</b> so'm  "
            f"<i>({_format_diff(rate)})</i>"
        )
    lines += ["", "<i>Manba: cbu.uz</i>"]
    return "\n".join(lines)


@router.message(F.text == BTN_RATES)
async def show_rates(message: Message) -> None:
    """Bugungi kurslarni ko'rsatadi."""
    try:
        rates = await fetch_rates()
    except CbuApiError:
        logger.exception("Kurslarni olib bo'lmadi")
        await message.answer(
            "😔 Markaziy bank saytidan kurslarni olib bo'lmadi.\n"
            "Birozdan keyin qayta urinib ko'ring."
        )
        return

    await message.answer(format_rates(rates))
