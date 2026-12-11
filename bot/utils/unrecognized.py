"""Bot tushunmagan xabarlarni faylga yozish.

Fayldagi bir qator:  2026-12-11 17:20:05 | unknown_word | ru | 100 olma
                     (vaqt | sabab | foydalanuvchi tili | matn)
Bu fayldan parser'ga qaysi so'zlarni qo'shish kerakligini bilib olish mumkin.
"""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

_logger = logging.getLogger("kursbot.unrecognized")
_logger.setLevel(logging.INFO)
_logger.propagate = False  # terminalga chiqmasin, faqat faylga

MAX_BYTES = 1_000_000  # 1 MB ga yetganda yangi fayl boshlanadi
BACKUP_COUNT = 3       # eng ko'pi 3 ta eski fayl saqlanadi


def close_unrecognized_log() -> None:
    """Log faylini yopadi (testlarda va qayta sozlashda kerak)."""
    for handler in list(_logger.handlers):
        _logger.removeHandler(handler)
        handler.close()


def setup_unrecognized_log(path: Path) -> None:
    """Yozuvlar shu faylga tushadigan qiladi (papkani ham yaratadi)."""
    close_unrecognized_log()
    path.parent.mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(
        path, maxBytes=MAX_BYTES, backupCount=BACKUP_COUNT, encoding="utf-8"
    )
    handler.setFormatter(
        logging.Formatter("%(asctime)s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
    )
    _logger.addHandler(handler)


def log_unrecognized(text: str, reason: str, lang: str) -> None:
    """Tushunilmagan xabarni bitta qatorga yozadi.

    Til ham yoziladi: qaysi tilda yozganlar ko'proq tushunilmayotganini ko'rish uchun.
    """
    one_line = text.replace("\r", "").replace("\n", " ⏎ ")
    _logger.info("%s | %s | %s", reason, lang, one_line)
