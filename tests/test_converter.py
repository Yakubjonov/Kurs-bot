"""Hisoblash va javob ko'rinishi uchun testlar.

Haqiqiy kurs har kuni o'zgaradi, shuning uchun bu yerda o'zgarmas soxta kurslar ishlatiladi.
"""

from datetime import date
from decimal import Decimal

import pytest

from bot.handlers.converter import convert, render_conversion
from bot.keyboards import AmountChoice, amount_choice_menu
from bot.services.cbu_api import Rate
from bot.utils.parser import EUR, RUB, USD, UZS, parse_amount

DAY = date(2026, 12, 11)
RATES = {
    USD: Rate(USD, "AQSH dollari", 1, Decimal("12000"), Decimal("10"), DAY),
    EUR: Rate(EUR, "EVRO", 1, Decimal("13000"), Decimal("-5"), DAY),
    RUB: Rate(RUB, "Rossiya rubli", 10, Decimal("1500"), Decimal("1"), DAY),  # 1 RUB = 150
}


# --- convert() ---------------------------------------------------------------

@pytest.mark.parametrize(
    ("amount", "source", "target", "expected"),
    [
        ("120000", UZS, USD, "10"),
        ("100", USD, UZS, "1200000"),
        ("13", USD, EUR, "12"),        # 13 * 12000 / 13000
        ("1500", UZS, RUB, "10"),      # Nominal = 10 hisobga olinadi
        ("10", RUB, UZS, "1500"),
        ("500", UZS, UZS, "500"),
    ],
)
def test_convert(amount: str, source: str, target: str, expected: str) -> None:
    assert convert(Decimal(amount), source, target, RATES) == Decimal(expected)


# --- Javob ko'rinishi --------------------------------------------------------

def _render(text: str) -> str:
    """Foydalanuvchi matnidan bot javobini yasaydi (Telegram'siz)."""
    parsed = parse_amount(text)
    return render_conversion(parsed.amount, parsed.currency or UZS, parsed.target, RATES)


def test_asked_currency_is_main_result() -> None:
    reply = _render("100 ming necha dollar")
    lines = reply.splitlines()

    assert lines[0] == "📥 Siz kiritdingiz: <b>100 000 so'm → $</b>"
    assert lines[2] == "🇺🇸 <b>8,33 $</b>"                # asosiy: qalin, tepada
    assert "<i>Boshqa valyutalarda:</i>" in lines
    assert "<i>🇪🇺 7,69 €</i>" in lines                    # qolganlari: qiya, pastda
    assert "<i>🇷🇺 666,67 ₽</i>" in lines
    assert lines.index("<i>🇪🇺 7,69 €</i>") > 2
    assert "<i>1 USD = 12 000,00 so'm</i>" in lines


def test_currency_to_som() -> None:
    reply = _render("100 dollar necha so'm")
    lines = reply.splitlines()

    assert lines[0] == "📥 Siz kiritdingiz: <b>100 $ → so'm</b>"
    assert lines[2] == "🇺🇿 <b>1 200 000 so'm</b>"
    assert "<i>🇪🇺 92,31 €</i>" in lines
    assert "<i>🇷🇺 8 000,00 ₽</i>" in lines
    assert not any(line.startswith("<i>🇺🇸") for line in lines)  # manba takrorlanmaydi


def test_currency_to_currency() -> None:
    reply = _render("1,5 mln qancha evro")
    assert reply.splitlines()[2] == "🇪🇺 <b>115,38 €</b>"


def test_plain_som_shows_all_currencies_equally() -> None:
    reply = _render("120 000")
    assert reply.splitlines()[0] == "📥 Siz kiritdingiz: <b>120 000 so'm</b>"
    assert "🇺🇸 <b>10,00 $</b>" in reply
    assert "🇪🇺 <b>9,23 €</b>" in reply
    assert "🇷🇺 <b>800,00 ₽</b>" in reply
    assert "Boshqa valyutalarda" not in reply


def test_currency_without_target_goes_to_som() -> None:
    reply = _render("100 $")
    assert reply.splitlines()[2] == "🇺🇿 <b>1 200 000 so'm</b>"


def test_tiny_result_gets_more_decimals() -> None:
    reply = _render("10 сум")
    assert "🇺🇸 <b>0,0008 $</b>" in reply


# --- Noaniq summa tugmalari --------------------------------------------------

def _labels(target: str | None) -> list[str]:
    menu = amount_choice_menu(Decimal("100"), target)
    return [button.text for row in menu.inline_keyboard for button in row]


def test_choice_menu_without_target() -> None:
    assert _labels(None) == ["100 000 so'm", "100 $", "100 €", "100 so'm"]


def test_choice_menu_hides_asked_currency() -> None:
    assert _labels(USD) == ["100 000 so'm", "100 €", "100 so'm"]
    assert _labels(UZS) == ["100 $", "100 €"]


def test_choice_menu_has_no_empty_rows() -> None:
    menu = amount_choice_menu(Decimal("100"), UZS)
    assert all(menu.inline_keyboard)


def test_choice_callback_round_trip() -> None:
    menu = amount_choice_menu(Decimal("100"), USD)
    for row in menu.inline_keyboard:
        for button in row:
            assert len(button.callback_data.encode()) <= 64  # Telegram cheklovi
            data = AmountChoice.unpack(button.callback_data)
            assert data.target == USD
            assert Decimal(data.amount) > 0
