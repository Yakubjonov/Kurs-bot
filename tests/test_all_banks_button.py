"""12.3: hisoblash javobidagi [🏦 Barcha banklar] tugmasi.

Tugma bank ma'lumoti bor bo'lsa chiqadi (eskirgan bo'lsa ham); bosilganda banklar
ro'yxati **yangi xabarda** ochiladi (hisoblash natijasi o'chib ketmaydi), tugmaning o'zi
hisoblash xabaridan olib tashlanadi (ikki marta bosilsa ikkinchi ro'yxat kelmaydi).
"""

import asyncio
from datetime import datetime
from pathlib import Path
from unittest.mock import AsyncMock

import pytest
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, Chat, Message, Update, User

from bot.handlers import banks, converter
from bot.handlers.converter import banks_currency
from bot.i18n import LANGUAGES, t
from bot.keyboards import AmountChoice, BankCurrency, OpenBanks, all_banks_button, bank_currency_menu
from bot.services.cbu_api import CbuApiError, Rate
from tests.test_banks_handler import SAMPLE, _feed, at, make_service, stored
from tests.test_smart_conversion import RATES, ROWS

USER = User(id=5, is_bot=False, first_name="Test")


def _message(text: str) -> Message:
    return Message(message_id=1, date=datetime(2026, 12, 13), chat=Chat(id=USER.id, type="private"),
                   from_user=USER, text=text)


def _callback(data: str) -> CallbackQuery:
    return CallbackQuery(id="1", from_user=USER, chat_instance="1",
                         message=_message("hisoblash natijasi"), data=data)


@pytest.fixture
def sent(monkeypatch: pytest.MonkeyPatch) -> dict[str, AsyncMock]:
    mocks = {"answer": AsyncMock(), "edit_text": AsyncMock(), "edit_reply_markup": AsyncMock(),
             "callback_answer": AsyncMock()}
    monkeypatch.setattr(Message, "answer", mocks["answer"])
    monkeypatch.setattr(Message, "edit_text", mocks["edit_text"])
    monkeypatch.setattr(Message, "edit_reply_markup", mocks["edit_reply_markup"])
    monkeypatch.setattr(CallbackQuery, "answer", mocks["callback_answer"])
    monkeypatch.setattr(banks, "cbu_rate_for", lambda currency: None)

    async def fake_rates() -> dict[str, Rate]:
        return RATES

    monkeypatch.setattr(converter, "fetch_rates", fake_rates)
    return mocks


def _convert(text: str, rows=ROWS, lang: str = "uz_latn"):
    """Foydalanuvchi summa yozdi: (javob matni, tugmalar)."""
    service = make_service(rows) if rows is not None else None
    asyncio.run(converter.convert_text(_message(text), lang=lang, bank_rates=service))
    return _last_answer()


def _last_answer():
    call = Message.answer.call_args   # fixture almashtirgan AsyncMock
    return call.args[0], call.kwargs.get("reply_markup")


# --- Tugma qachon chiqadi -------------------------------------------------------

@pytest.mark.parametrize("text, code", [
    ("100 $", "USD"),
    ("250 €", "EUR"),
    ("50 000 руб", "RUB"),
    ("1 mln", "USD"),                    # valyuta so'ralmagan: dollar
    ("1 mln necha evro", "EUR"),         # so'ralgan valyuta
    ("100 dollar necha evro", "USD"),    # valyutadan valyutaga: berilgan valyuta
    ("100 € necha dollar", "EUR"),
])
def test_button_opens_currency_of_the_pair(sent: dict[str, AsyncMock], text: str, code: str) -> None:
    _, markup = _convert(text)
    assert markup == all_banks_button(code)


def test_currency_to_currency_has_button_but_no_bank_block(sent: dict[str, AsyncMock]) -> None:
    text, markup = _convert("100 dollar necha evro")
    assert "🏦" not in text                   # 1-savol: A — bank bloki yo'q
    assert markup is not None                 # tugma bor


@pytest.mark.parametrize("source, target, code", [
    ("USD", "UZS", "USD"), ("UZS", "EUR", "EUR"), ("UZS", None, "USD"),
    ("RUB", "USD", "RUB"), ("UZS", "UZS", "USD"),
])
def test_banks_currency(source: str, target: str | None, code: str) -> None:
    assert banks_currency(source, target) == code


def test_stale_rates_still_show_button(sent: dict[str, AsyncMock]) -> None:
    stale = [stored("poytaxt", "Poytaxt bank", "12120", "12230", at(12, 9, 0))]
    text, markup = _convert("100 $", rows=stale)
    assert "🏦 ⚠️" in text
    assert markup == all_banks_button("USD")  # eski kurslarni ro'yxat ⚠️ bilan ko'rsatadi


@pytest.mark.parametrize("rows", [None, []])
def test_no_bank_data_no_button(sent: dict[str, AsyncMock], rows) -> None:
    text, markup = _convert("100 $", rows=rows)
    assert "🏦" not in text and markup is None   # javob bugungidek


def test_bank_failure_no_button(sent: dict[str, AsyncMock]) -> None:
    class Broken:
        async def get(self, currency: str):
            raise RuntimeError("baza yopiq")

    asyncio.run(converter.convert_text(_message("100 $"), bank_rates=Broken()))
    assert _last_answer()[1] is None


def test_cbu_unavailable_no_button(sent: dict[str, AsyncMock], monkeypatch: pytest.MonkeyPatch) -> None:
    async def broken_rates() -> dict[str, Rate]:
        raise CbuApiError("cbu.uz ishlamayapti")

    monkeypatch.setattr(converter, "fetch_rates", broken_rates)
    text, markup = _convert("100 $")
    assert text.endswith(t("uz_latn", "common.rates_unavailable")) and markup is None


@pytest.mark.parametrize("lang", LANGUAGES)
def test_button_text_in_user_language(sent: dict[str, AsyncMock], lang: str) -> None:
    _, markup = _convert("100 $", lang=lang)
    assert markup.inline_keyboard[0][0].text == t(lang, "convert.all_banks")
    assert markup == all_banks_button("USD", lang)


def test_ambiguous_amount_choice_replaces_buttons(sent: dict[str, AsyncMock]) -> None:
    data = AmountChoice(amount="100.00", currency="USD", target="")
    asyncio.run(converter.on_amount_choice(_callback(data.pack()), data, bank_rates=make_service(ROWS)))
    call = sent["edit_text"].call_args
    assert "🏦 Banklarda:" in call.args[0]
    assert call.kwargs["reply_markup"] == all_banks_button("USD")   # tanlov tugmalari o'rniga


def test_ambiguous_amount_choice_without_banks_removes_buttons(sent: dict[str, AsyncMock]) -> None:
    data = AmountChoice(amount="100.00", currency="USD", target="")
    asyncio.run(converter.on_amount_choice(_callback(data.pack()), data))
    assert sent["edit_text"].call_args.kwargs["reply_markup"] is None


# --- Tugma bosilganda -----------------------------------------------------------

def test_button_sends_new_message(sent: dict[str, AsyncMock]) -> None:
    rows = [*SAMPLE, stored("nbu", "NBU", "13040", "13250", at(13, 14, 0), "EUR")]
    data = OpenBanks(code="EUR")
    asyncio.run(banks.on_open_banks(_callback(data.pack()), data, make_service(rows)))

    sent["callback_answer"].assert_awaited_once_with()   # soat belgisi yo'qoladi
    sent["edit_text"].assert_not_called()                # hisoblash natijasi o'chmaydi
    call = sent["answer"].call_args
    assert call.args[0].startswith("<b>🏦 Banklarda yevro kursi</b>")
    assert call.kwargs["reply_markup"] == bank_currency_menu("EUR")
    assert call.kwargs["link_preview_options"].is_disabled is True


def test_button_is_removed_from_conversion_message(sent: dict[str, AsyncMock]) -> None:
    """Tugma olinadi, matn o'zgarmaydi; avval tugma olinadi, keyin ro'yxat yuboriladi."""
    order = []
    sent["edit_reply_markup"].side_effect = lambda **kwargs: order.append("remove")
    sent["answer"].side_effect = lambda *args, **kwargs: order.append("send")
    data = OpenBanks(code="USD")
    asyncio.run(banks.on_open_banks(_callback(data.pack()), data, make_service(SAMPLE)))
    sent["edit_reply_markup"].assert_awaited_once_with(reply_markup=None)
    sent["edit_text"].assert_not_called()                # hisoblash matni o'zgarmaydi
    assert order == ["remove", "send"]


def test_second_click_sends_nothing(sent: dict[str, AsyncMock]) -> None:
    """Ikki marta bosildi: tugma allaqachon olingan ("not modified") — ikkinchi ro'yxat yo'q."""
    sent["edit_reply_markup"].side_effect = TelegramBadRequest(
        method=None, message="Bad Request: message is not modified")
    data = OpenBanks(code="USD")
    asyncio.run(banks.on_open_banks(_callback(data.pack()), data, make_service(SAMPLE)))
    sent["callback_answer"].assert_awaited_once_with()   # soat belgisi baribir yo'qoladi
    sent["answer"].assert_not_called()


def test_list_is_sent_even_if_button_cannot_be_removed(sent: dict[str, AsyncMock], caplog) -> None:
    """Masalan, xabar 48 soatdan eski: tugma qoladi, lekin ro'yxat baribir keladi."""
    sent["edit_reply_markup"].side_effect = TelegramBadRequest(
        method=None, message="Bad Request: message can't be edited")
    data = OpenBanks(code="USD")
    asyncio.run(banks.on_open_banks(_callback(data.pack()), data, make_service(SAMPLE)))
    assert sent["answer"].call_args.args[0].startswith("<b>🏦 Banklarda dollar kursi</b>")
    assert "tugmani olib bo'lmadi" in caplog.text


@pytest.mark.parametrize("code", ["GBP", "UZS", ""])
def test_forged_currency_is_rejected(sent: dict[str, AsyncMock], code: str) -> None:
    data = OpenBanks(code=code)
    asyncio.run(banks.on_open_banks(_callback(data.pack()), data, make_service(SAMPLE)))
    assert sent["callback_answer"].call_args.args[0] == t("uz_latn", "common.old_button")
    assert sent["callback_answer"].call_args.kwargs["show_alert"] is True
    sent["answer"].assert_not_called()


def test_inaccessible_message_is_rejected(sent: dict[str, AsyncMock]) -> None:
    data = OpenBanks(code="USD")
    callback = CallbackQuery(id="1", from_user=USER, chat_instance="1", data=data.pack())  # xabarsiz
    asyncio.run(banks.on_open_banks(callback, data, make_service(SAMPLE)))
    assert sent["callback_answer"].call_args.kwargs["show_alert"] is True
    sent["answer"].assert_not_called()


def test_prefix_differs_from_currency_buttons() -> None:
    """"banks:USD" (yangi xabar) va "bank:USD" (shu xabarni tahrirlash) adashmasin."""
    assert OpenBanks(code="USD").pack() == "banks:USD"
    with pytest.raises(ValueError):
        OpenBanks.unpack(BankCurrency(code="USD").pack())
    with pytest.raises(ValueError):
        BankCurrency.unpack(OpenBanks(code="USD").pack())


def test_full_flow_button_reaches_open_banks(sent: dict[str, AsyncMock], tmp_path: Path) -> None:
    """Dispatcher orqali: tugma to'g'ri handler'ga yetadi (fallback yoki tahrirlash emas)."""
    update = Update(update_id=1, callback_query=_callback("banks:USD"))
    _feed(update, "ru", tmp_path, make_service(SAMPLE))
    sent["callback_answer"].assert_awaited_once_with()
    sent["edit_text"].assert_not_called()
    sent["edit_reply_markup"].assert_awaited_once_with(reply_markup=None)
    assert sent["answer"].call_args.args[0].startswith("<b>🏦 Курс доллара в банках</b>")
