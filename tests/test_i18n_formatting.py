"""Tilga mos formatlash testlari."""

from datetime import date
from decimal import Decimal

import pytest

from bot.utils.formatting import currency_sign, format_amount, format_date, format_number


@pytest.mark.parametrize(
    ("lang", "expected"),
    [
        ("uz_latn", "12 147,71"),
        ("uz_cyrl", "12 147,71"),
        ("ru", "12 147,71"),
        ("en", "12,147.71"),
    ],
)
def test_number_by_language(lang: str, expected: str) -> None:
    assert format_number(Decimal("12147.71"), 2, lang) == expected


@pytest.mark.parametrize(
    ("lang", "value", "expected"),
    [
        ("uz_latn", "1214771", "1 214 771"),
        ("en", "1214771", "1,214,771"),
        ("uz_latn", "1500.5", "1 500,50"),
        ("en", "1500.5", "1,500.50"),
        ("ru", "0.5", "0,50"),
        ("en", "0.5", "0.50"),
    ],
)
def test_amount_by_language(lang: str, value: str, expected: str) -> None:
    assert format_amount(Decimal(value), lang) == expected


@pytest.mark.parametrize(
    ("lang", "expected"),
    [
        ("uz_latn", "11.12.2026"),
        ("uz_cyrl", "11.12.2026"),
        ("ru", "11.12.2026"),
        ("en", "Dec 11, 2026"),
    ],
)
def test_date_by_language(lang: str, expected: str) -> None:
    assert format_date(date(2026, 12, 11), lang) == expected


def test_date_pads_day_and_month() -> None:
    assert format_date(date(2026, 3, 5), "uz_latn") == "05.03.2026"
    assert format_date(date(2026, 3, 5), "en") == "Mar 5, 2026"


@pytest.mark.parametrize(
    ("lang", "expected"),
    [("uz_latn", "so'm"), ("uz_cyrl", "сўм"), ("ru", "сум"), ("en", "UZS")],
)
def test_som_sign_by_language(lang: str, expected: str) -> None:
    assert currency_sign("UZS", lang) == expected


def test_foreign_signs_are_the_same_everywhere() -> None:
    for lang in ("uz_latn", "uz_cyrl", "ru", "en"):
        assert [currency_sign(c, lang) for c in ("USD", "EUR", "RUB")] == ["$", "€", "₽"]


def test_default_language_keeps_old_behaviour() -> None:
    assert format_number(Decimal("12147.71")) == "12 147,71"
    assert format_amount(Decimal("100000")) == "100 000"
