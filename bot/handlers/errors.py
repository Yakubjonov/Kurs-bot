"""Kutilmagan xatolar: bot to'xtamasin, foydalanuvchi javobsiz qolmasin.

main.py bu funksiyani dispatcher'ga ulaydi (dp.errors.register), shunda u
barcha router'lardagi xatolarni ushlaydi.
"""

import logging

from aiogram.types import ErrorEvent

from bot.i18n import DEFAULT_LANGUAGE, t

logger = logging.getLogger(__name__)


async def on_error(event: ErrorEvent, lang: str = DEFAULT_LANGUAGE) -> bool:
    """Xatoni logga yozadi va foydalanuvchiga xabar beradi.

    `lang` til middleware'idan keladi. Xato middleware'ning o'zida (masalan,
    bazada) bo'lsa, til noma'lum: o'zbekcha (lotin) ishlatiladi.
    """
    logger.error("Kutilmagan xato", exc_info=event.exception)

    text = t(lang, "common.unexpected_error")
    update = event.update
    try:
        if update.message is not None:
            await update.message.answer(text)
        elif update.callback_query is not None:
            await update.callback_query.answer(text, show_alert=True)
    except Exception:  # xabar yuborishning o'zi ham muvaffaqiyatsiz bo'lishi mumkin
        logger.exception("Foydalanuvchiga xato haqida xabar yuborib bo'lmadi")

    return True  # xato ushlandi
