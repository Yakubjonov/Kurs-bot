"""Barcha handler'larning router'larini bir joyga yig'adi."""

from aiogram import Router

from bot.handlers import banks, converter, fallback, help, language, rates, start


def get_routers() -> list[Router]:
    """Botga ulanadigan router'lar ro'yxati (tartibi muhim).

    banks ham valyuta tugmalarini (callback) ushlaydi: fallback'dan oldin turishi shart.
    converter har qanday matnni summa deb o'qiydi, shuning uchun u tugmalardan
    keyin turadi: aks holda "💵 Kurslar" kabi tugma matnlari ham unga tushardi.
    fallback esa qolgan hamma narsani ushlaydi, shuning uchun u ENG OXIRIDA.
    """
    return [
        start.router,
        language.router,
        help.router,
        rates.router,
        banks.router,
        converter.router,
        fallback.router,
    ]
