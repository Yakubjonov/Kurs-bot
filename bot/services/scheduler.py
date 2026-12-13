"""Fon vazifalari: botning asosiy ishi bilan bir vaqtda, davriy bajariladigan ishlar.

Misol: bank kurslarini har 5 daqiqada tekshirib, kerak bo'lsa yangilash (11.6);
keyinroq kurs ogohlantirishlari (12-bosqich).

    task = start_periodic("bank_rates", service.refresh_due, interval=300)
    ...
    await stop_task(task)   # bot to'xtaganda, baza yopilishidan OLDIN
"""

import asyncio
import logging
from collections.abc import Awaitable, Callable

logger = logging.getLogger(__name__)

Job = Callable[[], Awaitable[object]]


async def run_periodically(
    name: str,
    job: Job,
    interval: float,
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
) -> None:
    """job() ni DARHOL, keyin har `interval` soniyada chaqiradi.

    job() dagi xato vazifani to'xtatmaydi: logga yoziladi va keyingi safar yana urinadi.
    Vazifani faqat task.cancel() to'xtatadi (CancelledError Exception emas, shuning uchun
    pastdagi `except Exception` uni ushlamaydi).
    """
    logger.info("%s: fon vazifasi boshlandi (har %g soniyada)", name, interval)
    try:
        while True:
            try:
                await job()
            except Exception:
                logger.exception("%s: fon vazifasida xato, keyingi safar yana urinadi", name)
            await sleep(interval)
    finally:
        logger.info("%s: fon vazifasi to'xtadi", name)


def start_periodic(name: str, job: Job, interval: float) -> asyncio.Task[None]:
    """Fon vazifasini ishga tushiradi va uni boshqarish uchun Task qaytaradi."""
    return asyncio.create_task(run_periodically(name, job, interval), name=name)


async def stop_task(task: asyncio.Task) -> None:
    """Vazifani to'xtatadi va u haqiqatan tugashini kutadi."""
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
