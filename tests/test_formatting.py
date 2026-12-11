"""bot/utils/formatting.py uchun testlar."""

from decimal import Decimal

import pytest

from bot.utils.formatting import format_amount, format_number


@pytest.mark.parametrize(
    ("value", "decimals", "expected"),
    [
        ("12147.71", 2, "12 147,71"),
        ("147.47", 2, "147,47"),
        ("1500", 0, "1 500"),
        ("0.005", 2, "0,01"),  # yaxlitlash: 5 yuqoriga
        ("1234567.891", 2, "1 234 567,89"),
        ("0.00082", 4, "0,0008"),
    ],
)
def test_format_number(value: str, decimals: int, expected: str) -> None:
    assert format_number(Decimal(value), decimals) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("100000", "100 000"),
        ("1500000.0", "1 500 000"),
        ("1500.5", "1 500,50"),
        ("0.5", "0,50"),
        ("99.999", "100"),  # 2 xonaga yaxlitlangach butun bo'ladi
    ],
)
def test_format_amount(value: str, expected: str) -> None:
    assert format_amount(Decimal(value)) == expected
