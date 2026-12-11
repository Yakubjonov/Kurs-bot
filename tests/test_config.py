"""bot/config.py uchun testlar."""

from pathlib import Path

import pytest

from bot.config import BASE_DIR, DEFAULT_DB_PATH, load_config


@pytest.fixture(autouse=True)
def fake_token(monkeypatch: pytest.MonkeyPatch) -> None:
    # Muhitda bor qiymatni load_dotenv almashtirmaydi: .env dagi haqiqiy token ishlatilmaydi
    monkeypatch.setenv("BOT_TOKEN", "123:test")


def test_default_db_path(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DB_PATH", "")
    assert load_config().db_path == DEFAULT_DB_PATH == BASE_DIR / "data" / "kursbot.db"


def test_relative_db_path_is_inside_project(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DB_PATH", "other/bot.db")
    assert load_config().db_path == BASE_DIR / "other" / "bot.db"


def test_absolute_db_path_is_kept(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("DB_PATH", str(tmp_path / "x.db"))
    assert load_config().db_path == tmp_path / "x.db"
