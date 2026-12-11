"""Handler'lar uchun testlar (Telegram'siz).

Message.answer kabi yuborish metodlari soxta funksiyaga almashtiriladi:
bot nima yubormoqchi bo'lganini yozib olamiz va tekshiramiz.
"""

import asyncio
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from unittest.mock import AsyncMock

import pytest
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, Chat, ErrorEvent, Message, Update, User

from bot.handlers import converter, fallback
from bot.handlers.errors import on_error
from bot.i18n import t
from bot.keyboards import AmountChoice
from bot.services.cbu_api import Rate
from bot.utils.unrecognized import close_unrecognized_log, setup_unrecognized_log

DAY = date(2026, 12, 11)
RATES = {
    "USD": Rate("USD", "AQSH dollari", 1, Decimal("12000"), Decimal("0"), DAY),
    "EUR": Rate("EUR", "EVRO", 1, Decimal("13000"), Decimal("0"), DAY),
    "RUB": Rate("RUB", "Rossiya rubli", 1, Decimal("150"), Decimal("0"), DAY),
}
USER = User(id=1, is_bot=False, first_name="Test")


def make_message(text: str | None = None) -> Message:
    return Message(
        message_id=1,
        date=datetime(2026, 12, 11),
        chat=Chat(id=1, type="private"),
        from_user=USER,
        text=text,
    )


def make_callback(data: str) -> CallbackQuery:
    return CallbackQuery(
        id="1", from_user=USER, chat_instance="1", message=make_message("savol"), data=data
    )


@pytest.fixture
def sent(monkeypatch: pytest.MonkeyPatch) -> dict[str, AsyncMock]:
    """Telegram'ga yuborish metodlarini soxta funksiyalarga almashtiradi."""
    mocks = {
        "answer": AsyncMock(),
        "edit_text": AsyncMock(),
        "callback_answer": AsyncMock(),
    }
    monkeypatch.setattr(Message, "answer", mocks["answer"])
    monkeypatch.setattr(Message, "edit_text", mocks["edit_text"])
    monkeypatch.setattr(CallbackQuery, "answer", mocks["callback_answer"])

    async def fake_rates() -> dict[str, Rate]:
        return RATES

    monkeypatch.setattr(converter, "fetch_rates", fake_rates)
    return mocks


@pytest.fixture
def log_file(tmp_path: Path):
    path = tmp_path / "unrecognized.log"
    setup_unrecognized_log(path)
    yield path
    close_unrecognized_log()


def _reply(mock: AsyncMock) -> str:
    return mock.call_args.args[0]


# --- Hisoblash -----------------------------------------------------------------

def test_conversion_reply(sent: dict[str, AsyncMock]) -> None:
    asyncio.run(converter.convert_text(make_message("120 ming necha dollar")))
    reply = _reply(sent["answer"])
    assert reply.startswith("📥 Siz kiritdingiz: <b>120 000 so'm → $</b>")
    assert "🇺🇸 <b>10,00 $</b>" in reply


def test_unrecognized_text_is_explained_and_logged(
    sent: dict[str, AsyncMock], log_file: Path
) -> None:
    asyncio.run(converter.convert_text(make_message("100 olma")))

    reply = _reply(sent["answer"])
    assert "📥 Siz kiritdingiz: 100 olma" in reply
    assert "«olma»" in reply
    assert "Masalan" in reply  # to'g'ri yozish namunalari
    assert log_file.read_text(encoding="utf-8").strip().endswith(
        "unknown_word | uz_latn | 100 olma"
    )


def test_small_number_asks_with_buttons(sent: dict[str, AsyncMock]) -> None:
    asyncio.run(converter.convert_text(make_message("100")))
    markup = sent["answer"].call_args.kwargs["reply_markup"]
    labels = [button.text for row in markup.inline_keyboard for button in row]
    assert labels == ["100 000 so'm", "100 $", "100 €", "100 so'm"]


def test_button_choice_edits_message(sent: dict[str, AsyncMock]) -> None:
    data = AmountChoice(amount="100.00", currency="USD", target="")
    asyncio.run(converter.on_amount_choice(make_callback(data.pack()), data))
    assert "🇺🇿 <b>1 200 000 so'm</b>" in _reply(sent["edit_text"])


def test_double_click_is_ignored(sent: dict[str, AsyncMock]) -> None:
    sent["edit_text"].side_effect = TelegramBadRequest(
        method=None, message="Bad Request: message is not modified"
    )
    data = AmountChoice(amount="100.00", currency="USD", target="")
    asyncio.run(converter.on_amount_choice(make_callback(data.pack()), data))  # xato yo'q


def test_forged_button_data_is_rejected(sent: dict[str, AsyncMock]) -> None:
    data = AmountChoice(amount="NaN", currency="USD", target="")
    asyncio.run(converter.on_amount_choice(make_callback(data.pack()), data))
    assert sent["callback_answer"].call_args.kwargs["show_alert"] is True
    sent["edit_text"].assert_not_called()


# --- Fallback ----------------------------------------------------------------

def test_unknown_command(sent: dict[str, AsyncMock]) -> None:
    asyncio.run(fallback.unknown_command(make_message("/salom")))
    assert _reply(sent["answer"]) == t("uz_latn", "fallback.unknown_command")


def test_sticker_or_photo(sent: dict[str, AsyncMock]) -> None:
    asyncio.run(fallback.not_text(make_message(None)))
    assert _reply(sent["answer"]) == t("uz_latn", "fallback.not_text")


def test_old_button(sent: dict[str, AsyncMock]) -> None:
    asyncio.run(fallback.old_button(make_callback("amt:100.00:USD")))
    assert sent["callback_answer"].call_args.args[0] == t("uz_latn", "common.old_button")


# --- Umumiy xato ushlagich ---------------------------------------------------

def test_error_handler_answers_message(sent: dict[str, AsyncMock]) -> None:
    event = ErrorEvent(
        update=Update(update_id=1, message=make_message("100")),
        exception=RuntimeError("kutilmagan"),
    )
    assert asyncio.run(on_error(event)) is True
    assert _reply(sent["answer"]) == t("uz_latn", "common.unexpected_error")


def test_error_handler_answers_callback(sent: dict[str, AsyncMock]) -> None:
    event = ErrorEvent(
        update=Update(update_id=1, callback_query=make_callback("x")),
        exception=RuntimeError("kutilmagan"),
    )
    asyncio.run(on_error(event))
    assert sent["callback_answer"].call_args.kwargs["show_alert"] is True


def test_error_handler_survives_send_failure(sent: dict[str, AsyncMock]) -> None:
    sent["answer"].side_effect = RuntimeError("tarmoq yo'q")
    event = ErrorEvent(
        update=Update(update_id=1, message=make_message("100")),
        exception=RuntimeError("kutilmagan"),
    )
    assert asyncio.run(on_error(event)) is True  # o'zi qulamaydi
