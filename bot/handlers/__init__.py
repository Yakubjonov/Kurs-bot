"""Barcha handler'larning router'larini bir joyga yig'adi."""

from aiogram import Router

from bot.handlers import help, rates, start


def get_routers() -> list[Router]:
    """Botga ulanadigan router'lar ro'yxati (tartibi muhim)."""
    return [
        start.router,
        help.router,
        rates.router,
    ]
