"""12.2: hisoblash javobida banklardagi eng yaxshi narx ("aqlli" hisoblash).

Namunalar PLAN.md dagi "12-bosqich" bo'limidan. Markaziy bank: USD 12 185,77,
EUR 13 141,13, RUB 147,22. Banklar: USD — NBU 12 150 / 12 240, Hamkorbank 12 130 / 12 240,
Poytaxt (eskirgan); EUR — NBU 13 040 / 13 250; RUB — Hamkorbank 122 / 148.
"""

import asyncio
from datetime import date, datetime
from decimal import Decimal
from unittest.mock import AsyncMock

import pytest
from aiogram.types import CallbackQuery, Chat, Message, User

from bot.handlers import converter
from bot.handlers.converter import load_boards, render_conversion, visible_length, wrap_line
from bot.i18n import LANGUAGES, t
from bot.keyboards import AmountChoice
from bot.services.cbu_api import Rate
from bot.utils.parser import UZS, parse_amount
from tests.test_banks_handler import SAMPLE, at, make_service, stored

DAY = date(2026, 12, 13)
RATES = {
    "USD": Rate("USD", "AQSH dollari", 1, Decimal("12185.77"), Decimal("0"), DAY),
    "EUR": Rate("EUR", "EVRO", 1, Decimal("13141.13"), Decimal("0"), DAY),
    "RUB": Rate("RUB", "Rossiya rubli", 1, Decimal("147.22"), Decimal("0"), DAY),
}
ROWS = [
    *SAMPLE,
    stored("nbu", "NBU", "13040", "13250", at(13, 14, 0), "EUR"),
    stored("hamkorbank", "Hamkorbank", "122", "148", at(13, 14, 0), "RUB"),
]


def boards_from(rows) -> dict:
    return asyncio.run(load_boards(make_service(rows)))


BOARDS = boards_from(ROWS)


def render(text: str, lang: str = "uz_latn", boards: dict | None = BOARDS) -> str:
    parsed = parse_amount(text)
    return render_conversion(parsed.amount, parsed.currency or UZS, parsed.target, RATES, lang, boards)


# --- Namunalar (PLAN.md) ------------------------------------------------------

def test_sample_100_dollars_uz() -> None:
    assert render("100 $") == "\n".join([
        "📥 Siz kiritdingiz: <b>100 $ → so'm</b>",
        "",
        "🏛 Markaziy bank kursi bo'yicha:",
        "🇺🇿 <b>1 218 577 so'm</b>",
        "<i>🇪🇺 92,73 € · 🇷🇺 8 277,25 ₽</i>",
        "",
        "🏦 Banklarda:",
        "💰 100 $ sotsangiz, olasiz:",
        "     <b>1 215 000 so'm</b> — NBU",
        "🛒 100 $ olish uchun to'laysiz:",
        "     <b>1 224 000 so'm</b> — NBU, Hamkorbank",
        "",
        "<i>1 USD = 12 185,77 so'm</i>",
        "<i>Markaziy bank kursi, 13.12.2026</i>",
    ])


def test_sample_100_dollars_ru() -> None:
    lines = render("100 $", "ru").splitlines()
    assert lines[2:11] == [
        "🏛 По курсу ЦБ:",
        "🇺🇿 <b>1 218 577 сум</b>",
        "<i>🇪🇺 92,73 € · 🇷🇺 8 277,25 ₽</i>",
        "",
        "🏦 В банках:",
        "💰 Продадите 100 $ — получите:",
        "     <b>1 215 000 сум</b> — NBU",
        "🛒 Купить 100 $ — заплатите:",
        "     <b>1 224 000 сум</b> — NBU, Hamkorbank",
    ]


def test_sample_1_mln_uz() -> None:
    assert render("1 mln") == "\n".join([
        "📥 Siz kiritdingiz: <b>1 000 000 so'm</b>",
        "",
        "🏛 Markaziy bank kursi bo'yicha:",
        "🇺🇸 <b>82,06 $</b>",
        "🇪🇺 <b>76,10 €</b>",
        "🇷🇺 <b>6 792,56 ₽</b>",
        "",
        "🏦 Banklarda olsangiz:",
        "🇺🇸 <b>81,70 $</b> — NBU, Hamkorbank",
        "🇪🇺 <b>75,47 €</b> — NBU",
        "🇷🇺 <b>6 756,76 ₽</b> — Hamkorbank",
        "",
        "<i>Markaziy bank kursi, 13.12.2026</i>",
    ])


def test_sample_1_mln_ru() -> None:
    lines = render("1 млн", "ru").splitlines()
    assert lines[7:11] == [
        "🏦 Купить в банках:",
        "🇺🇸 <b>81,70 $</b> — NBU, Hamkorbank",
        "🇪🇺 <b>75,47 €</b> — NBU",
        "🇷🇺 <b>6 756,76 ₽</b> — Hamkorbank",
    ]


@pytest.mark.parametrize("lang, text", [("uz_latn", "100 dollar necha evro"),
                                        ("ru", "100 долларов в евро")])
def test_sample_currency_to_currency_has_no_bank_block(lang: str, text: str) -> None:
    lines = render(text, lang).splitlines()
    assert lines[3] == "🇪🇺 <b>92,73 €</b>"
    assert "🏦" not in render(text, lang)       # 1-savol: A — bank bloki yo'q
    uzs = t(lang, "currency.UZS")
    assert lines[4] == f"<i>🇺🇿 1 218 577 {uzs} · 🇷🇺 8 277,25 ₽</i>"


def test_som_with_asked_currency_buys_first_then_reverse() -> None:
    lines = render("1 mln necha dollar").splitlines()
    assert lines[lines.index("🏦 Banklarda:") + 1:][:5] == [
        "🛒 1 000 000 so'mga olasiz:",
        "     <b>81,70 $</b> — NBU, Hamkorbank",
        "💰 1 000 000 so'm olish uchun",      # 33 belgidan uzun: avtomatik bo'linadi
        "     sotasiz:",
        "     <b>82,30 $</b> — NBU",
    ]


def test_long_russian_verb_line_wraps_after_comma() -> None:
    lines = render("1 млн сколько долларов", "ru").splitlines()
    start = lines.index("💰 Чтобы получить 1 000 000 сум,")
    assert lines[start + 1:start + 3] == ["     продайте:", "     <b>82,30 $</b> — NBU"]


def test_verbs_in_every_language() -> None:
    expected = {
        "uz_cyrl": ("💰 100 $ сотсангиз, оласиз:", "🛒 100 $ олиш учун тўлайсиз:"),
        "en": ("💰 Sell 100 $ — you get:", "🛒 Buy 100 $ — you pay:"),
    }
    for lang, (sell, buy) in expected.items():
        text = render("100 $", lang)
        assert sell in text and buy in text
    assert "🛒 1 000 000 сўмга оласиз:" in render("1 млн неча доллар", "uz_cyrl")
    assert "💰 To get 1,000,000 UZS, sell:" in render("1 million in dollars", "en")


# --- Qoidalar -----------------------------------------------------------------

def test_euro_amount_uses_euro_banks() -> None:
    text = render("100 €")
    assert "💰 100 € sotsangiz, olasiz:\n     <b>1 304 000 so'm</b> — NBU" in text
    assert "🛒 100 € olish uchun to'laysiz:\n     <b>1 325 000 so'm</b> — NBU" in text


def test_no_fresh_rates_one_line_and_no_stale_math() -> None:
    stale = boards_from([stored("poytaxt", "Poytaxt bank", "12120", "12230", at(12, 9, 0))])
    text = render("100 $", boards=stale)
    assert "🏦 ⚠️ So'nggi 24 soatda yangilangan bank kursi yo'q" in text.splitlines()
    assert "1 223 000" not in text and "1 212 000" not in text   # eski kurs bilan hisob yo'q
    assert "🏦 ⚠️" in render("1 mln", boards=stale)


def test_no_bank_data_at_all_looks_like_before() -> None:
    for boards in (None, {}, boards_from([])):
        text = render("100 $", boards=boards)
        assert "🏦" not in text
        assert text.splitlines()[-1] == "<i>Markaziy bank kursi, 13.12.2026</i>"


def test_currency_without_fresh_rate_is_skipped_in_plain_som() -> None:
    rows = [*SAMPLE, stored("nbu", "NBU", "13040", "13250", at(11, 9, 0), "EUR")]   # EUR eski
    lines = render("1 mln", boards=boards_from(rows)).splitlines()
    assert "🇺🇸 <b>81,70 $</b> — NBU, Hamkorbank" in lines
    assert not any(line.startswith("🇪🇺") and "—" in line for line in lines)


def test_more_than_two_banks_shows_plus_n() -> None:
    rows = [stored(code, name, "12150", "12240", at(13, 14, 0))
            for code, name in (("a", "Alfa"), ("b", "Beta"), ("c", "Gamma"), ("d", "Delta"))]
    text = render("100 $", boards=boards_from(rows))
    assert "     <b>1 215 000 so'm</b> — Alfa, Beta +2" in text.splitlines()


def test_bank_names_are_html_escaped() -> None:
    rows = [stored("x", "A&B", "12150", "12240", at(13, 14, 0))]
    assert "     <b>1 215 000 so'm</b> — A&amp;B" in render("100 $", boards=boards_from(rows)).splitlines()


@pytest.mark.parametrize("lang", LANGUAGES)
@pytest.mark.parametrize("text", ["100 $", "1 mln", "1 mln necha dollar", "100 dollar necha evro",
                                  "250 €", "50 000 руб"])
def test_reply_fits_phone_screen(lang: str, text: str) -> None:
    """≤ 16 qator; qatorlar ≤ 33 belgi (boshidagi chekinish sanalmaydi: bo'sh joy Telegram
    shriftida tor). Istisno: 12-bosqichdan oldingi birinchi ("📥 ...") va oxirgi qator
    (ruscha "Курс Центрального банка, 13.12.2026" — 35); bank blokida istisno yo'q."""
    lines = render(text, lang).splitlines()
    assert len(lines) <= 16
    for line in lines[1:-1]:
        assert visible_length(line) <= 33, line


# --- wrap_line ----------------------------------------------------------------

def test_wrap_line_keeps_short_line() -> None:
    assert wrap_line("💰 100 $ sotsangiz, olasiz:") == ["💰 100 $ sotsangiz, olasiz:"]


def test_wrap_line_never_splits_a_number() -> None:
    line = "💰 1 000 000 000 000 so'm olish uchun sotasiz:"
    parts = wrap_line(line)
    assert parts == ["💰 1 000 000 000 000 so'm olish", "     uchun sotasiz:"]
    assert all(visible_length(part) <= 33 for part in parts)


def test_wrap_line_without_break_point_stays_as_is() -> None:
    assert wrap_line("x" * 40) == ["x" * 40]


def test_visible_length_ignores_tags_and_indent() -> None:
    assert visible_length("     <b>1 224 000 so'm</b> — NBU, Hamkorbank") == 32
    assert visible_length("🏦 ⚠️ test") == 8


# --- Handler'lar --------------------------------------------------------------

USER = User(id=3, is_bot=False, first_name="Test")


def _message(text: str) -> Message:
    return Message(message_id=1, date=datetime(2026, 12, 13), chat=Chat(id=3, type="private"),
                   from_user=USER, text=text)


@pytest.fixture
def sent(monkeypatch: pytest.MonkeyPatch) -> dict[str, AsyncMock]:
    mocks = {"answer": AsyncMock(), "edit_text": AsyncMock(), "callback_answer": AsyncMock()}
    monkeypatch.setattr(Message, "answer", mocks["answer"])
    monkeypatch.setattr(Message, "edit_text", mocks["edit_text"])
    monkeypatch.setattr(CallbackQuery, "answer", mocks["callback_answer"])

    async def fake_rates() -> dict[str, Rate]:
        return RATES

    monkeypatch.setattr(converter, "fetch_rates", fake_rates)
    return mocks


def test_handler_uses_bank_rates(sent: dict[str, AsyncMock]) -> None:
    asyncio.run(converter.convert_text(_message("100 $"), bank_rates=make_service(ROWS)))
    assert "💰 100 $ sotsangiz, olasiz:\n     <b>1 215 000 so'm</b> — NBU" in sent["answer"].call_args.args[0]


def test_handler_without_bank_rates_works_as_before(sent: dict[str, AsyncMock]) -> None:
    asyncio.run(converter.convert_text(_message("100 $")))
    assert "🏦" not in sent["answer"].call_args.args[0]


def test_bank_failure_does_not_break_conversion(sent: dict[str, AsyncMock], caplog) -> None:
    class Broken:
        async def get(self, currency: str):
            raise RuntimeError("baza yopiq")

    asyncio.run(converter.convert_text(_message("100 $"), bank_rates=Broken()))
    reply = sent["answer"].call_args.args[0]
    assert "🇺🇿 <b>1 218 577 so'm</b>" in reply and "🏦" not in reply
    assert "Bank kurslarini o'qib bo'lmadi" in caplog.text


def test_ambiguous_amount_button_shows_bank_block(sent: dict[str, AsyncMock]) -> None:
    data = AmountChoice(amount="100.00", currency="USD", target="")
    callback = CallbackQuery(id="1", from_user=USER, chat_instance="1",
                             message=_message("savol"), data=data.pack())
    asyncio.run(converter.on_amount_choice(callback, data, bank_rates=make_service(ROWS)))
    assert "🛒 100 $ olish uchun to'laysiz:\n     <b>1 224 000 so'm</b>" in sent["edit_text"].call_args.args[0]
