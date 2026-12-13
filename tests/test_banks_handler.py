"""bot/handlers/banks.py uchun testlar (11.7): xabar matni, tugmalar, bo'sh holatlar.

Telegram'siz: Message.answer / edit_text va CallbackQuery.answer soxta funksiyalar.
Kurslar soxta repozitoriydan, lekin saralash va "eng yaxshi" ni haqiqiy
BankRatesService.get bajaradi.
"""

import asyncio
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from unittest.mock import AsyncMock

import pytest
from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, Chat, Message, Update, User

from bot.db.banks import StoredRate
from bot.db.database import Database
from bot.db.users import UserRepository
from bot.handlers import banks
from bot.handlers.banks import BANKUZ_LINK, format_board
from bot.i18n import LANGUAGES, t
from bot.keyboards import BankCurrency, bank_currency_menu
from bot.services.banks.base import TASHKENT, BankRate
from bot.services.banks.service import BankBoard, BankRatesService
from bot.services.cbu_api import CURRENCIES
from tests.test_language import _dispatcher

NOW = datetime(2026, 12, 13, 15, 0, tzinfo=TASHKENT)
CBU_USD = Decimal("12185.77")


def at(day: int, hour: int, minute: int) -> datetime:
    return datetime(2026, 12, day, hour, minute, tzinfo=TASHKENT)


def stored(code: str, name: str, buy: str, sell: str, updated: datetime,
           currency: str = "USD") -> StoredRate:
    rate = BankRate(currency, Decimal(buy), Decimal(sell), updated)
    return StoredRate(code, name, rate, NOW)


# Dizayndagi namuna: NBU va Hamkorbank bugungi, Poytaxt 30 soatlik (eskirgan)
SAMPLE = [
    stored("nbu", "NBU", "12150", "12240", at(13, 14, 31)),
    stored("hamkorbank", "Hamkorbank", "12130", "12240", at(13, 14, 36)),
    stored("poytaxt", "Poytaxt bank", "12120", "12230", at(12, 9, 0)),
]


class FakeRepository:
    def __init__(self, rows: list[StoredRate]) -> None:
        self.rows = rows

    async def latest(self, currency: str) -> list[StoredRate]:
        return [row for row in self.rows if row.rate.currency == currency]


def make_service(rows: list[StoredRate], ready: bool = True) -> BankRatesService:
    service = BankRatesService(FakeRepository(rows), banks=[], providers={}, now=lambda: NOW)
    if ready:
        asyncio.run(service.refresh_due())   # banklar yo'q: darhol tugaydi, "tayyor" bo'ladi
    return service


def board(rows: list[StoredRate], currency: str = "USD", ready: bool = True) -> BankBoard:
    return asyncio.run(make_service(rows, ready).get(currency))


# --- Xabar matni ----------------------------------------------------------------

def test_sample_message_uz_latn() -> None:
    """Tasdiqlangan dizayndagi namuna harfma-harf."""
    assert format_board(board(SAMPLE), CBU_USD, "uz_latn") == "\n".join([
        "<b>🏦 Banklarda dollar kursi</b>",
        "",
        "🛒 Dollar olish uchun eng arzon:",
        "     <b>NBU, Hamkorbank — 12 240 so'm</b>",
        "💰 Dollar sotish uchun eng qimmat:",
        "     <b>NBU — 12 150 so'm</b>",
        "",
        "NBU · 🕒 14:31",
        "   Olish 12 240 · Sotish 12 150",
        "Hamkorbank · 🕒 14:36",
        "   Olish 12 240 · Sotish 12 130",
        "Poytaxt bank · ⚠️ 12.12 09:00",
        "   Olish 12 230 · Sotish 12 120",
        "",
        "⚠️ — 24 soatdan oldin yangilangan",
        "🏛 Markaziy bank: 12 185,77 so'm",
        "<i>Kassadagi naqd pul kurslari.</i>",
        f"<i>Manba: {BANKUZ_LINK}, banklar saytlari</i>",
    ])


def test_sample_message_russian() -> None:
    text = format_board(board(SAMPLE), CBU_USD, "ru")
    for line in (
        "<b>🏦 Курс доллара в банках</b>",
        "🛒 Купить доллар дешевле всего:",
        "     <b>NBU, Hamkorbank — 12 240 сум</b>",
        "💰 Продать доллар дороже всего:",
        "   Купить 12 240 · Продать 12 150",
        "⚠️ — обновлено более 24 часов назад",
        "🏛 Курс ЦБ: 12 185,77 сум",
        "<i>Курсы обмена наличных в кассах.</i>",
        f"<i>Источник: {BANKUZ_LINK}, сайты банков</i>",
    ):
        assert line in text.splitlines()


def test_sample_message_uz_cyrillic() -> None:
    text = format_board(board(SAMPLE), CBU_USD, "uz_cyrl")
    assert "🛒 Долларни олиш учун энг арзон:" in text
    assert "     <b>NBU, Hamkorbank — 12 240 сўм</b>" in text
    assert "   Олиш 12 240 · Сотиш 12 150" in text
    assert "🏛 Марказий банк: 12 185,77 сўм" in text


def test_english_numbers_and_full_month_name() -> None:
    rows = [*SAMPLE, stored("x", "Xbank", "12100", "12250", at(12, 20, 15))]   # kecha, 19 soat
    lines = format_board(board(rows), CBU_USD, "en").splitlines()
    assert "     <b>NBU, Hamkorbank — 12,240 UZS</b>" in lines
    assert "NBU · 🕒 14:31" in lines
    assert "Xbank · 🕒 December 12, 20:15" in lines
    assert "Poytaxt bank · ⚠️ December 12, 09:00" in lines
    assert "   Buy 12,240 · Sell 12,150" in lines


def test_yesterday_fresh_rate_shows_date() -> None:
    rows = [stored("nbu", "NBU", "12150", "12240", at(12, 20, 15))]
    assert "NBU · 🕒 12.12 20:15" in format_board(board(rows), None, "uz_latn")


@pytest.mark.parametrize("currency", ["EUR", "RUB"])
def test_other_currencies_change_titles(currency: str) -> None:
    rows = [stored("nbu", "NBU", "13000", "13300", at(13, 14, 0), "EUR"),
            stored("nbu", "NBU", "120", "160", at(13, 14, 0), "RUB")]
    uz = format_board(board(rows, currency), None, "uz_latn")
    ru = format_board(board(rows, currency), None, "ru")
    if currency == "EUR":
        assert "<b>🏦 Banklarda yevro kursi</b>" in uz and "🛒 Yevro olish uchun eng arzon:" in uz
        assert "<b>🏦 Курс евро в банках</b>" in ru and "🛒 Купить евро дешевле всего:" in ru
    else:
        assert "<b>🏦 Banklarda rubl kursi</b>" in uz and "💰 Rubl sotish uchun eng qimmat:" in uz
        assert "<b>🏦 Курс рубля в банках</b>" in ru and "🛒 Купить рубли дешевле всего:" in ru


@pytest.mark.parametrize("currency", CURRENCIES)
@pytest.mark.parametrize("lang", LANGUAGES)
def test_every_currency_has_texts(currency: str, lang: str) -> None:
    for key in ("title", "best_buy", "best_sell"):
        assert t(lang, f"banks.{currency}.{key}")


def test_best_rates_only_from_fresh() -> None:
    """Poytaxt eng arzon (12 230), lekin eskirgan: eng yaxshi hisobiga kirmaydi."""
    text = format_board(board(SAMPLE), None, "uz_latn")
    assert "     <b>NBU, Hamkorbank — 12 240 so'm</b>" in text
    assert "Poytaxt bank —" not in text


def test_all_stale_shows_one_line_instead_of_best() -> None:
    rows = [stored("nbu", "NBU", "12150", "12240", at(12, 9, 0)),
            stored("poytaxt", "Poytaxt bank", "12120", "12230", at(11, 9, 0))]
    lines = format_board(board(rows), None, "uz_latn").splitlines()
    assert lines[:4] == [
        "<b>🏦 Banklarda dollar kursi</b>",
        "",
        "⚠️ So'nggi 24 soatda yangilangan kurs yo'q",
        "",
    ]
    assert "<b>" not in "\n".join(lines[1:])      # qalin eng yaxshi kurs yo'q
    assert "⚠️ — 24 soatdan oldin yangilangan" in lines


def test_stale_note_only_when_something_is_stale() -> None:
    fresh_only = format_board(board(SAMPLE[:2]), None, "uz_latn")
    assert "24 soatdan oldin" not in fresh_only
    assert "⚠️" not in fresh_only


def test_cbu_line_hidden_without_cbu_rate() -> None:
    text = format_board(board(SAMPLE), None, "uz_latn")
    assert "Markaziy bank" not in text
    assert "so'm" in text   # so'm faqat eng yaxshi kurslar qatorida qoladi


def test_som_only_in_best_lines_and_cbu() -> None:
    lines = format_board(board(SAMPLE), CBU_USD, "uz_latn").splitlines()
    assert [line for line in lines if "so'm" in line] == [
        "     <b>NBU, Hamkorbank — 12 240 so'm</b>",
        "     <b>NBU — 12 150 so'm</b>",
        "🏛 Markaziy bank: 12 185,77 so'm",
    ]


@pytest.mark.parametrize("lang", LANGUAGES)
def test_bank_lines_fit_phone_screen(lang: str) -> None:
    """Bank qatorlari ~32 belgi. Eng uzuni: inglizcha "Poytaxt bank · ⚠️ December 12, 09:00"
    (35; oyning to'liq nomi dizaynda tanlangan). Ko'rinmas U+FE0F (⚠️ ichida) sanalmaydi."""
    rows = [*SAMPLE, stored("x", "Hamkorbank", "12100", "12250", at(12, 20, 15))]
    text = format_board(board(rows), CBU_USD, lang)
    bank_lines = [line.replace("️", "") for line in text.splitlines() if "·" in line]
    assert len(bank_lines) == 8
    assert max(len(line) for line in bank_lines) <= (35 if lang == "en" else 33)


@pytest.mark.parametrize("lang", LANGUAGES)
def test_empty_before_first_refresh_says_loading(lang: str) -> None:
    assert format_board(board([], ready=False), CBU_USD, lang) == t(lang, "banks.loading")


@pytest.mark.parametrize("lang", LANGUAGES)
def test_empty_after_refresh_says_unavailable(lang: str) -> None:
    assert format_board(board([], ready=True), CBU_USD, lang) == t(lang, "banks.unavailable")


def test_rates_shown_even_before_first_refresh() -> None:
    """Bot qayta ishga tushgan: bazada oldingi kurslar bor — "yuklanmoqda" emas, kurslar."""
    assert "NBU · 🕒 14:31" in format_board(board(SAMPLE, ready=False), None, "uz_latn")


def test_bank_names_are_html_escaped() -> None:
    rows = [stored("x", "A&B <bank>", "12150", "12240", at(13, 14, 0))]
    text = format_board(board(rows), None, "uz_latn")
    assert "A&amp;B &lt;bank&gt; · 🕒 14:00" in text


# --- Tugmalar --------------------------------------------------------------------

def test_currency_buttons_mark_selected() -> None:
    menu = bank_currency_menu("EUR")
    assert [[b.text for b in row] for row in menu.inline_keyboard] == [
        ["🇺🇸 USD", "🇪🇺 EUR ✓", "🇷🇺 RUB"]]
    assert [b.callback_data for b in menu.inline_keyboard[0]] == ["bank:USD", "bank:EUR", "bank:RUB"]


USER = User(id=5, is_bot=False, first_name="Test", language_code="uz")


def make_message(text: str | None = None) -> Message:
    return Message(message_id=1, date=datetime(2026, 12, 13), chat=Chat(id=USER.id, type="private"),
                   from_user=USER, text=text)


def make_callback(data: str) -> CallbackQuery:
    return CallbackQuery(id="1", from_user=USER, chat_instance="1",
                         message=make_message("eski matn"), data=data)


@pytest.fixture
def sent(monkeypatch: pytest.MonkeyPatch) -> dict[str, AsyncMock]:
    mocks = {"answer": AsyncMock(), "edit_text": AsyncMock(), "callback_answer": AsyncMock()}
    monkeypatch.setattr(Message, "answer", mocks["answer"])
    monkeypatch.setattr(Message, "edit_text", mocks["edit_text"])
    monkeypatch.setattr(CallbackQuery, "answer", mocks["callback_answer"])
    monkeypatch.setattr(banks, "cbu_rate_for", lambda currency: None)
    return mocks


def test_menu_button_sends_usd_at_once(sent: dict[str, AsyncMock]) -> None:
    asyncio.run(banks.show_banks(make_message("🏦 Banklar"), make_service(SAMPLE)))
    call = sent["answer"].call_args
    assert call.args[0].startswith("<b>🏦 Banklarda dollar kursi</b>")
    assert call.kwargs["reply_markup"] == bank_currency_menu("USD")
    assert call.kwargs["link_preview_options"].is_disabled is True


def test_currency_button_edits_same_message(sent: dict[str, AsyncMock]) -> None:
    rows = [*SAMPLE, stored("nbu", "NBU", "13000", "13300", at(13, 14, 0), "EUR")]
    data = BankCurrency(code="EUR")
    asyncio.run(banks.on_bank_currency(make_callback(data.pack()), data, make_service(rows)))

    sent["callback_answer"].assert_awaited_once_with()     # soat belgisi yo'qoladi
    sent["answer"].assert_not_called()                     # yangi xabar yo'q
    call = sent["edit_text"].call_args
    assert call.args[0].startswith("<b>🏦 Banklarda yevro kursi</b>")
    assert call.kwargs["reply_markup"] == bank_currency_menu("EUR")
    assert call.kwargs["link_preview_options"].is_disabled is True


def test_empty_state_keeps_buttons(sent: dict[str, AsyncMock]) -> None:
    data = BankCurrency(code="RUB")
    asyncio.run(banks.on_bank_currency(make_callback(data.pack()), data, make_service(SAMPLE)))
    call = sent["edit_text"].call_args
    assert call.args[0] == t("uz_latn", "banks.unavailable")
    assert call.kwargs["reply_markup"] == bank_currency_menu("RUB")


def test_same_button_again_is_quiet(sent: dict[str, AsyncMock]) -> None:
    sent["edit_text"].side_effect = TelegramBadRequest(
        method=None, message="Bad Request: message is not modified")
    data = BankCurrency(code="USD")
    asyncio.run(banks.on_bank_currency(make_callback(data.pack()), data, make_service(SAMPLE)))
    sent["callback_answer"].assert_awaited_once_with()


def test_other_telegram_errors_are_not_hidden(sent: dict[str, AsyncMock]) -> None:
    sent["edit_text"].side_effect = TelegramBadRequest(method=None, message="Bad Request: chat not found")
    data = BankCurrency(code="USD")
    with pytest.raises(TelegramBadRequest):
        asyncio.run(banks.on_bank_currency(make_callback(data.pack()), data, make_service(SAMPLE)))


def test_forged_currency_is_rejected(sent: dict[str, AsyncMock]) -> None:
    data = BankCurrency(code="GBP")
    asyncio.run(banks.on_bank_currency(make_callback(data.pack()), data, make_service(SAMPLE)))
    assert sent["callback_answer"].call_args.kwargs["show_alert"] is True
    sent["edit_text"].assert_not_called()


def test_cbu_rate_comes_from_cache_without_network(monkeypatch: pytest.MonkeyPatch) -> None:
    from bot.services.cbu_api import Rate

    rates = {"USD": Rate("USD", "AQSH dollari", 1, CBU_USD, Decimal("0"), NOW.date())}
    monkeypatch.setattr(banks, "cached_rates", lambda: rates)
    assert banks.cbu_rate_for("USD") == CBU_USD
    assert banks.cbu_rate_for("EUR") is None
    monkeypatch.setattr(banks, "cached_rates", lambda: None)
    assert banks.cbu_rate_for("USD") is None


# --- To'liq oqim: Dispatcher orqali, foydalanuvchi tilida -------------------------

BOT = Bot("42:TEST")


def _feed(update: Update, lang: str, tmp_path: Path, service: BankRatesService) -> None:
    async def scenario() -> None:
        db = await Database.connect(tmp_path / "k.db")
        try:
            users = UserRepository(db)
            await users.set_language(USER.id, lang)
            dp = _dispatcher(users)
            dp["bank_rates"] = service
            await dp.feed_update(BOT, update)
        finally:
            await db.close()

    asyncio.run(scenario())


def test_full_flow_menu_button_in_russian(sent: dict[str, AsyncMock], tmp_path: Path) -> None:
    _feed(Update(update_id=1, message=make_message("🏦 Банки")), "ru", tmp_path, make_service(SAMPLE))
    assert sent["answer"].call_args.args[0].startswith("<b>🏦 Курс доллара в банках</b>")


def test_full_flow_button_reaches_banks_not_fallback(sent: dict[str, AsyncMock], tmp_path: Path) -> None:
    update = Update(update_id=1, callback_query=make_callback("bank:RUB"))
    rows = [*SAMPLE, stored("nbu", "NBU", "120", "160", at(13, 14, 0), "RUB")]
    _feed(update, "en", tmp_path, make_service(rows))
    assert sent["edit_text"].call_args.args[0].startswith("<b>🏦 Rouble rates at banks</b>")
    sent["callback_answer"].assert_awaited_once_with()
