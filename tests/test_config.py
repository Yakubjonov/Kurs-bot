"""bot/config.py uchun testlar."""

import logging
from collections.abc import Iterator
from pathlib import Path

import pytest

from bot.config import BASE_DIR, DEFAULT_DB_PATH, ConfigError, load_config
from main import configure_logging


@pytest.fixture(autouse=True)
def fake_env(monkeypatch: pytest.MonkeyPatch) -> None:
    # Muhitda bor qiymatni load_dotenv almashtirmaydi: .env dagi haqiqiy qiymatlar
    # (token, LOG_LEVEL) testlarga ta'sir qilmaydi
    monkeypatch.setenv("BOT_TOKEN", "123:test")
    monkeypatch.setenv("LOG_LEVEL", "")


def test_default_db_path(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DB_PATH", "")
    assert load_config().db_path == DEFAULT_DB_PATH == BASE_DIR / "data" / "kursbot.db"


def test_relative_db_path_is_inside_project(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DB_PATH", "other/bot.db")
    assert load_config().db_path == BASE_DIR / "other" / "bot.db"


def test_absolute_db_path_is_kept(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("DB_PATH", str(tmp_path / "x.db"))
    assert load_config().db_path == tmp_path / "x.db"


# --- LOG_LEVEL ---


def test_default_log_level() -> None:
    assert load_config().log_level == "INFO"


@pytest.mark.parametrize(
    ("value", "expected"),
    [("DEBUG", "DEBUG"), ("warning", "WARNING"), (" Error ", "ERROR")],
)
def test_valid_log_level(monkeypatch: pytest.MonkeyPatch, value: str, expected: str) -> None:
    monkeypatch.setenv("LOG_LEVEL", value)
    assert load_config().log_level == expected


@pytest.mark.parametrize("value", ["verbose", "10", "WARN"])
def test_invalid_log_level(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    monkeypatch.setenv("LOG_LEVEL", value)
    with pytest.raises(ConfigError, match="LOG_LEVEL"):
        load_config()


# --- main.configure_logging ---


@pytest.fixture
def restore_log_levels() -> Iterator[None]:
    """Test o'zgartirgan logger darajalarini qaytaradi (boshqa testlarga ta'sir qilmasin)."""
    root, event = logging.getLogger(), logging.getLogger("aiogram.event")
    saved = root.level, event.level
    yield
    root.setLevel(saved[0])
    event.setLevel(saved[1])


@pytest.mark.parametrize(
    ("level", "root_level", "event_level"),
    [
        # odatda: bizniki INFO, har bir update qatori (INFO) yashiriladi
        ("INFO", logging.INFO, logging.WARNING),
        # DEBUG: hammasi ko'rinadi
        ("DEBUG", logging.DEBUG, logging.DEBUG),
        # aiogram.event umumiy darajadan pastga tushmaydi
        ("ERROR", logging.ERROR, logging.ERROR),
    ],
)
@pytest.mark.usefixtures("restore_log_levels")
def test_configure_logging(level: str, root_level: int, event_level: int) -> None:
    configure_logging(level)
    assert logging.getLogger().level == root_level
    assert logging.getLogger("aiogram.event").level == event_level
