"""Bot sozlamalari: .env faylidan o'qiladi."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# Loyihaning asosiy papkasi (bot/ papkasidan bitta yuqorida)
BASE_DIR = Path(__file__).resolve().parent.parent


class ConfigError(Exception):
    """Sozlamalarda xato bo'lsa chiqadigan xato turi."""


DEFAULT_DB_PATH = BASE_DIR / "data" / "kursbot.db"


@dataclass(frozen=True)
class Config:
    """Bot ishlashi uchun kerakli sozlamalar."""

    bot_token: str
    db_path: Path = DEFAULT_DB_PATH


def load_config() -> Config:
    """.env faylini o'qib, sozlamalarni qaytaradi."""
    load_dotenv(BASE_DIR / ".env")

    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise ConfigError(
            "BOT_TOKEN topilmadi. .env faylini oching va BOT_TOKEN= dan keyin "
            "@BotFather bergan tokenni yozing."
        )

    # Nisbiy yo'l loyiha papkasiga nisbatan: "data/kursbot.db"
    db_path = Path(os.getenv("DB_PATH", "").strip() or DEFAULT_DB_PATH)
    if not db_path.is_absolute():
        db_path = BASE_DIR / db_path

    return Config(bot_token=token, db_path=db_path)
