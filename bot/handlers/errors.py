"""Kutilmagan xatolar: bot to'xtamasin, foydalanuvchi javobsiz qolmasin.

main.py bu funksiyani dispatcher'ga ulaydi (dp.errors.register), shunda u
barcha router'lardagi xatolarni ushlaydi.
"""

import logging

from aiogram.types import ErrorEvent

logger = logging.getLogger(__name__)

ERROR_TEXT = "⚠️ Kutilmagan xato yuz berdi. Birozdan keyin qayta urinib ko'ring."


async def on_error(event: ErrorEvent) -> bool:
    """Xatoni logga yozadi va foydalanuvchiga xabar beradi."""
    logger.error("Kutilmagan xato", exc_info=event.exception)

    update = event.update
    try:
        if update.message is not None:
            await update.message.answer(ERROR_TEXT)
        elif update.callback_query is not None:
            await update.callback_query.answer(ERROR_TEXT, show_alert=True)
    except Exception:  # xabar yuborishning o'zi ham muvaffaqiyatsiz bo'lishi mumkin
        logger.exception("Foydalanuvchiga xato haqida xabar yuborib bo'lmadi")

    return True  # xato ushlandi
