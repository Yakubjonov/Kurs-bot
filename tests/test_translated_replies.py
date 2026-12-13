"""Javoblar tanlangan tilda: MenuButton filtri, menyu, hisoblash, kurslar, xatolar."""

import asyncio
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from unittest.mock import AsyncMock

import pytest
from aiogram import Bot
from aiogram.types import Chat, Message, Update, User

from bot.db.database import Database
from bot.db.users import UserRepository
from bot.filters import MenuButton
from bot.handlers import converter, rates
from bot.handlers.converter import render_conversion, render_error
from bot.handlers.help import help_text
from bot.handlers.rates import format_rates
from bot.i18n import LANGUAGES, t
from bot.keyboards import amount_choice_menu, main_menu
from bot.services.cbu_api import Rate
from bot.utils.parser import EUR, RUB, USD, UZS, ErrorKind, ParseError, parse_amount
from bot.utils.unrecognized import close_unrecognized_log, setup_unrecognized_log
from tests.test_language import _dispatcher

DAY = date(2026, 12, 11)
RATES = {
    USD: Rate(USD, "AQSH dollari", 1, Decimal("12000"), Decimal("10"), DAY),
    EUR: Rate(EUR, "EVRO", 1, Decimal("13000"), Decimal("-5"), DAY),
    RUB: Rate(RUB, "Rossiya rubli", 10, Decimal("1500"), Decimal("0"), DAY),
}
MENU_KEYS = ("rates", "banks", "convert", "help", "language")


# --- MenuButton ---------------------------------------------------------------

def _matches(key: str, text: str | None) -> bool:
    message = Message(
        message_id=1, date=datetime(2026, 12, 11), chat=Chat(id=1, type="private"), text=text
    )
    return asyncio.run(MenuButton(key)(message))


@pytest.mark.parametrize("key", MENU_KEYS)
@pytest.mark.parametrize("lang", LANGUAGES)
def test_menu_button_recognised_in_every_language(key: str, lang: str) -> None:
    assert _matches(key, t(lang, f"menu.{key}"))


@pytest.mark.parametrize("key", MENU_KEYS)
def test_menu_button_does_not_match_other_buttons(key: str) -> None:
    for other in MENU_KEYS:
        if other != key:
            for lang in LANGUAGES:
                assert not _matches(key, t(lang, f"menu.{other}"))


def test_menu_button_ignores_plain_text_and_stickers() -> None:
    assert not _matches("rates", "Kurslar")  # belgisiz, boshqa matn
    assert not _matches("rates", None)       # stiker, rasm


# --- Menyu va tugmalar --------------------------------------------------------

@pytest.mark.parametrize("lang", LANGUAGES)
def test_main_menu_in_language(lang: str) -> None:
    menu = main_menu(lang)
    rows = [[button.text for button in row] for row in menu.keyboard]
    assert rows == [
        [t(lang, "menu.rates"), t(lang, "menu.banks")],
        [t(lang, "menu.convert")],                       # keng tugma
        [t(lang, "menu.help"), t(lang, "menu.language")],
    ]
    assert menu.resize_keyboard is True
    assert menu.input_field_placeholder == t(lang, "menu.placeholder")


def test_amount_choice_buttons_in_english() -> None:
    menu = amount_choice_menu(Decimal("100"), None, "en")
    labels = [button.text for row in menu.inline_keyboard for button in row]
    assert labels == ["100,000 UZS", "100 $", "100 €", "100 UZS"]


# --- Matnlar ------------------------------------------------------------------

def test_conversion_in_english() -> None:
    parsed = parse_amount("100 ming necha dollar")
    lines = render_conversion(parsed.amount, UZS, parsed.target, RATES, "en").splitlines()
    assert lines[0] == "📥 You entered: <b>100,000 UZS → $</b>"
    assert lines[2] == "🏛 At the Central Bank rate:"
    assert lines[3] == "🇺🇸 <b>8.33 $</b>"
    assert lines[4] == "<i>🇪🇺 7.69 € · 🇷🇺 666.67 ₽</i>"
    assert "<i>1 USD = 12,000.00 UZS</i>" in lines
    assert lines[-1] == "<i>Central Bank rate, Dec 11, 2026</i>"


def test_conversion_in_uzbek_cyrillic_and_russian() -> None:
    cyrl = render_conversion(Decimal("100"), USD, None, RATES, "uz_cyrl")
    assert "🇺🇿 <b>1 200 000 сўм</b>" in cyrl
    assert "📥 Сиз киритдингиз" in cyrl
    ru = render_conversion(Decimal("100"), USD, None, RATES, "ru")
    assert "🇺🇿 <b>1 200 000 сум</b>" in ru
    assert ru.splitlines()[-1].endswith("11.12.2026</i>")


@pytest.mark.parametrize("lang", LANGUAGES)
@pytest.mark.parametrize("kind", list(ErrorKind))
def test_every_parser_error_has_text(lang: str, kind: ErrorKind) -> None:
    reply = render_error("x", ParseError(kind, "olma"), lang)
    assert t(lang, "convert.examples") in reply


def test_error_limits_use_language_number_format() -> None:
    assert "1,000,000,000,000" in render_error("x", ParseError(ErrorKind.TOO_LARGE), "en")
    assert "1 000 000 000 000" in render_error("x", ParseError(ErrorKind.TOO_LARGE), "ru")


def test_rates_in_english() -> None:
    text = format_rates(RATES, "en")
    assert "📅 Dec 11, 2026" in text
    assert "🇺🇸 1 USD = <b>12,000.00</b> UZS  <i>(▲ +10.00)</i>" in text
    assert "<i>(unchanged)</i>" in text  # RUB


def test_rates_in_uzbek_cyrillic() -> None:
    text = format_rates(RATES, "uz_cyrl")
    assert "<b>12 000,00</b> сўм" in text
    assert "📅 11.12.2026" in text


@pytest.mark.parametrize("lang", LANGUAGES)
def test_help_names_buttons_as_in_menu(lang: str) -> None:
    text = help_text(lang)
    for key in ("rates", "banks", "convert", "language"):
        assert t(lang, f"menu.{key}") in text


# --- To'liq oqim: foydalanuvchi tili bo'yicha javob ------------------------------

USER = User(id=7, is_bot=False, first_name="Test", language_code="uz")
BOT = Bot("42:TEST")


def _update(text: str) -> Update:
    message = Message(
        message_id=1,
        date=datetime(2026, 12, 11),
        chat=Chat(id=USER.id, type="private"),
        from_user=USER,
        text=text,
    )
    return Update(update_id=1, message=message)


@pytest.fixture
def answer(monkeypatch: pytest.MonkeyPatch) -> AsyncMock:
    mock = AsyncMock()
    monkeypatch.setattr(Message, "answer", mock)

    async def fake_rates() -> dict[str, Rate]:
        return RATES

    monkeypatch.setattr(rates, "fetch_rates", fake_rates)
    monkeypatch.setattr(converter, "fetch_rates", fake_rates)
    return mock


def _send_as(lang: str, text: str, tmp_path: Path) -> None:
    async def scenario() -> None:
        db = await Database.connect(tmp_path / "k.db")
        try:
            users = UserRepository(db)
            await users.set_language(USER.id, lang)
            await _dispatcher(users).feed_update(BOT, _update(text))
        finally:
            await db.close()

    asyncio.run(scenario())


def test_old_menu_button_answers_in_current_language(answer: AsyncMock, tmp_path: Path) -> None:
    """Tilni inglizchaga o'zgartirgan, lekin eski ruscha menyudagi tugmani bosgan."""
    _send_as("en", "💵 Курсы", tmp_path)
    assert answer.call_args.args[0].startswith("<b>💱 Central Bank rates</b>")


def test_amount_answers_in_user_language(answer: AsyncMock, tmp_path: Path) -> None:
    _send_as("uz_cyrl", "100 $", tmp_path)
    assert "🇺🇿 <b>1 200 000 сўм</b>" in answer.call_args.args[0]


def test_unrecognized_logged_with_language(answer: AsyncMock, tmp_path: Path) -> None:
    log = tmp_path / "unrecognized.log"
    setup_unrecognized_log(log)
    try:
        _send_as("ru", "100 olma", tmp_path)
    finally:
        close_unrecognized_log()
    assert t("ru", "convert.errors.unknown_word", word="olma") in answer.call_args.args[0]
    assert log.read_text(encoding="utf-8").strip().endswith("unknown_word | ru | 100 olma")


def test_unexpected_error_answered_in_user_language(
    answer: AsyncMock, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def broken() -> dict[str, Rate]:
        raise RuntimeError("kutilmagan")

    monkeypatch.setattr(rates, "fetch_rates", broken)
    _send_as("en", "💵 Rates", tmp_path)
    assert answer.call_args.args[0] == t("en", "common.unexpected_error")
