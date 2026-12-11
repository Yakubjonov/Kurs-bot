"""Valyuta kurslari: "💵 Kurslar" tugmasi."""

import logging

from aiogram import Router
from aiogram.types import Message

from bot.filters import MenuButton
from bot.i18n import DEFAULT_LANGUAGE, t
from bot.services.cbu_api import CbuApiError, Rate, fetch_rates
from bot.utils.formatting import CURRENCY_FLAGS, currency_sign, format_date, format_number

logger = logging.getLogger(__name__)

router = Router(name="rates")


def _format_diff(rate: Rate, lang: str = DEFAULT_LANGUAGE) -> str:
    """Kechagiga nisbatan o'zgarishni ko'rsatadi: ▲ +26,31 / ▼ -0,51."""
    diff = rate.diff_per_unit
    if diff > 0:
        return f"▲ +{format_number(diff, lang=lang)}"
    if diff < 0:
        return f"▼ -{format_number(-diff, lang=lang)}"
    return t(lang, "rates.unchanged")


def format_rates(rates: dict[str, Rate], lang: str = DEFAULT_LANGUAGE) -> str:
    """Kurslarni Telegram xabari ko'rinishiga keltiradi."""
    any_rate = next(iter(rates.values()))
    lines = [
        t(lang, "rates.title"),
        t(lang, "rates.date", date=format_date(any_rate.date, lang)),
        "",
    ]
    for rate in rates.values():
        lines.append(
            t(
                lang,
                "rates.line",
                flag=CURRENCY_FLAGS.get(rate.code, "💱"),
                code=rate.code,
                rate=format_number(rate.per_unit, lang=lang),
                uzs=currency_sign("UZS", lang),
                diff=_format_diff(rate, lang),
            )
        )
    lines += ["", t(lang, "rates.source")]
    return "\n".join(lines)


@router.message(MenuButton("rates"))
async def show_rates(message: Message, lang: str = DEFAULT_LANGUAGE) -> None:
    """Bugungi kurslarni ko'rsatadi."""
    try:
        rates = await fetch_rates()
    except CbuApiError:
        logger.exception("Kurslarni olib bo'lmadi")
        await message.answer(t(lang, "common.rates_unavailable"))
        return

    await message.answer(format_rates(rates, lang))
