"""Til tanlash: taxmin, kesh, middleware va to'liq oqim (Dispatcher orqali, Telegram'siz)."""

import asyncio
from datetime import datetime
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock

import pytest
from aiogram import Bot, Dispatcher
from aiogram.types import CallbackQuery, Chat, Message, Update, User

from bot.db.database import Database
from bot.db.users import UserRepository
from bot.i18n import guess_language, t
from bot.keyboards import LanguageChoice
from bot.middlewares.language import LanguageMiddleware
from main import bot_commands, create_dispatcher

USER_ID = 42


# --- guess_language ----------------------------------------------------------

@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("ru", "ru"),
        ("ru-RU", "ru"),
        ("en", "en"),
        ("en-US", "en"),
        ("EN", "en"),
        ("uz", "uz_latn"),
        ("de", "uz_latn"),
        ("", "uz_latn"),
        (None, "uz_latn"),
    ],
)
def test_guess_language(code: str | None, expected: str) -> None:
    assert guess_language(code) == expected


# --- UserRepository keshi ----------------------------------------------------

def test_language_is_cached_after_first_read(tmp_path: Path) -> None:
    async def scenario() -> None:
        db = await Database.connect(tmp_path / "k.db")
        try:
            users = UserRepository(db)
            await users.set_language(USER_ID, "ru")
            # Bazadan to'g'ridan-to'g'ri o'chiramiz: kesh buni bilmaydi
            await db.connection.execute("DELETE FROM users")
            await db.connection.commit()
            assert await users.get_language(USER_ID) == "ru"  # keshdan
            assert await UserRepository(db).get_language(USER_ID) is None  # yangi kesh
        finally:
            await db.close()

    asyncio.run(scenario())


def test_cached_none_is_replaced_after_choice(tmp_path: Path) -> None:
    async def scenario() -> None:
        db = await Database.connect(tmp_path / "k.db")
        try:
            users = UserRepository(db)
            assert await users.get_language(USER_ID) is None  # "yo'q" ham keshlanadi
            await users.set_language(USER_ID, "en")
            assert await users.get_language(USER_ID) == "en"
        finally:
            await db.close()

    asyncio.run(scenario())


# --- Middleware --------------------------------------------------------------

def _run_middleware(users: UserRepository, user: User | None) -> dict[str, Any]:
    seen: dict[str, Any] = {}

    async def handler(event: Any, data: dict[str, Any]) -> None:
        seen.update(data)

    data = {"event_from_user": user} if user else {}
    asyncio.run(LanguageMiddleware(users)(handler, object(), data))
    return seen


class FakeUsers:
    """Bazasiz UserRepository o'rnini bosuvchi."""

    def __init__(self, saved: dict[int, str]) -> None:
        self.saved = saved

    async def get_language(self, user_id: int) -> str | None:
        return self.saved.get(user_id)


def test_middleware_uses_saved_language() -> None:
    user = User(id=1, is_bot=False, first_name="A", language_code="ru")
    data = _run_middleware(FakeUsers({1: "uz_cyrl"}), user)
    assert data["lang"] == "uz_cyrl"
    assert data["lang_chosen"] is True


def test_middleware_guesses_from_telegram_when_not_chosen() -> None:
    user = User(id=1, is_bot=False, first_name="A", language_code="ru")
    data = _run_middleware(FakeUsers({}), user)
    assert data["lang"] == "ru"
    assert data["lang_chosen"] is False


def test_middleware_without_user_uses_default() -> None:
    data = _run_middleware(FakeUsers({}), None)
    assert data["lang"] == "uz_latn"
    assert data["lang_chosen"] is False


# --- Telegram buyruqlar menyusi -------------------------------------------------

def test_bot_commands_per_language() -> None:
    assert [c.command for c in bot_commands("uz_latn")] == ["start", "help", "til"]
    assert [c.command for c in bot_commands("uz_cyrl")] == ["start", "help", "til"]
    assert [c.command for c in bot_commands("ru")] == ["start", "help", "language"]
    assert bot_commands("en")[2].description == t("en", "commands.language")
    assert bot_commands("ru")[0].description == t("ru", "commands.start")


# --- To'liq oqim: Dispatcher + middleware + handler'lar ------------------------

_DISPATCHER: Dispatcher | None = None


def _dispatcher(users: UserRepository) -> Dispatcher:
    """Bitta Dispatcher (router'lar faqat bir marta ulanadi), har testga o'z bazasi."""
    global _DISPATCHER
    if _DISPATCHER is None:
        _DISPATCHER = create_dispatcher(users)
    for middleware in _DISPATCHER.update.outer_middleware:
        if isinstance(middleware, LanguageMiddleware):
            middleware.users = users
    return _DISPATCHER


TG_USER = User(id=USER_ID, is_bot=False, first_name="Test", language_code="uz")
BOT = Bot("42:TEST")  # tarmoqqa chiqmaydi: yuborish metodlari soxta


def _message(text: str) -> Message:
    return Message(
        message_id=1,
        date=datetime(2026, 12, 11),
        chat=Chat(id=USER_ID, type="private"),
        from_user=TG_USER,
        text=text,
    )


def _text_update(text: str) -> Update:
    return Update(update_id=1, message=_message(text))


def _click_update(data: str) -> Update:
    callback = CallbackQuery(
        id="1", from_user=TG_USER, chat_instance="1", message=_message("prompt"), data=data
    )
    return Update(update_id=2, callback_query=callback)


@pytest.fixture
def sent(monkeypatch: pytest.MonkeyPatch) -> dict[str, AsyncMock]:
    mocks = {"answer": AsyncMock(), "delete": AsyncMock(), "callback_answer": AsyncMock()}
    monkeypatch.setattr(Message, "answer", mocks["answer"])
    monkeypatch.setattr(Message, "delete", mocks["delete"])
    monkeypatch.setattr(CallbackQuery, "answer", mocks["callback_answer"])
    return mocks


def _last_text(mock: AsyncMock) -> str:
    return mock.call_args.args[0]


def _greeting(lang: str) -> str:
    return t(lang, "start.greeting", name="<b>Test</b>")


def test_first_start_asks_language_in_all_four(sent: dict[str, AsyncMock], tmp_path: Path) -> None:
    async def scenario() -> None:
        db = await Database.connect(tmp_path / "k.db")
        try:
            users = UserRepository(db)
            await _dispatcher(users).feed_update(BOT, _text_update("/start"))

            text = _last_text(sent["answer"])
            for lang in ("uz_latn", "uz_cyrl", "ru", "en"):
                assert t(lang, "language.prompt") in text
            markup = sent["answer"].call_args.kwargs["reply_markup"]
            labels = [b.text for row in markup.inline_keyboard for b in row]
            assert labels == ["🇺🇿 O'zbekcha", "🇺🇿 Ўзбекча", "🇷🇺 Русский", "🇬🇧 English"]
            assert await users.get_language(USER_ID) is None  # hali hech narsa saqlanmagan
        finally:
            await db.close()

    asyncio.run(scenario())


def test_choice_is_saved_and_used_next_time(sent: dict[str, AsyncMock], tmp_path: Path) -> None:
    async def scenario() -> None:
        db = await Database.connect(tmp_path / "k.db")
        try:
            users = UserRepository(db)
            dp = _dispatcher(users)

            await dp.feed_update(BOT, _click_update(LanguageChoice(code="en").pack()))
            assert await users.get_language(USER_ID) == "en"
            sent["delete"].assert_awaited_once()            # til so'rovi o'chirildi
            assert _last_text(sent["answer"]) == _greeting("en")  # birinchi marta: salom

            await dp.feed_update(BOT, _text_update("/start"))  # endi til so'ralmaydi
            assert _last_text(sent["answer"]) == _greeting("en")
        finally:
            await db.close()

    asyncio.run(scenario())


def test_choice_survives_bot_restart(sent: dict[str, AsyncMock], tmp_path: Path) -> None:
    path = tmp_path / "kursbot.db"

    async def first_run() -> None:
        db = await Database.connect(path)
        await _dispatcher(UserRepository(db)).feed_update(
            BOT, _click_update(LanguageChoice(code="uz_cyrl").pack())
        )
        await db.close()

    async def second_run() -> None:
        db = await Database.connect(path)  # yangi ulanish, bo'sh kesh
        try:
            await _dispatcher(UserRepository(db)).feed_update(BOT, _text_update("/start"))
            assert _last_text(sent["answer"]) == _greeting("uz_cyrl")
        finally:
            await db.close()

    asyncio.run(first_run())
    asyncio.run(second_run())


@pytest.mark.parametrize("text", ["/til", "/language", "🌐 Til", "🌐 Тил", "🌐 Язык", "🌐 Language"])
def test_language_can_be_changed_from_any_entry(
    sent: dict[str, AsyncMock], tmp_path: Path, text: str
) -> None:
    async def scenario() -> None:
        db = await Database.connect(tmp_path / "k.db")
        try:
            users = UserRepository(db)
            await users.set_language(USER_ID, "uz_latn")
            dp = _dispatcher(users)

            await dp.feed_update(BOT, _text_update(text))
            assert t("ru", "language.prompt") in _last_text(sent["answer"])

            await dp.feed_update(BOT, _click_update(LanguageChoice(code="ru").pack()))
            assert await users.get_language(USER_ID) == "ru"
            assert _last_text(sent["answer"]) == "✅ Язык выбран: 🇷🇺 Русский"
        finally:
            await db.close()

    asyncio.run(scenario())


def test_forged_language_is_rejected(sent: dict[str, AsyncMock], tmp_path: Path) -> None:
    async def scenario() -> None:
        db = await Database.connect(tmp_path / "k.db")
        try:
            users = UserRepository(db)
            await _dispatcher(users).feed_update(BOT, _click_update("lang:de"))
            assert sent["callback_answer"].call_args.kwargs["show_alert"] is True
            assert await UserRepository(db).get_language(USER_ID) is None
            sent["answer"].assert_not_called()
        finally:
            await db.close()

    asyncio.run(scenario())
