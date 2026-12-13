"""bot/services/banks/offers.py uchun testlar (12.1): eng yaxshi bank narxi bo'yicha hisob."""

from decimal import ROUND_HALF_UP, Decimal

from bot.services.banks.offers import (
    BankOffer,
    buy_currency_cost,
    buy_with_som,
    sell_currency,
    sell_for_som,
)
from tests.test_banks_handler import SAMPLE, at, board, stored

USD_BOARD = board(SAMPLE)   # NBU 12 150 / 12 240, Hamkorbank 12 130 / 12 240, Poytaxt eskirgan


def cents(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def test_sell_currency_uses_highest_selling_price() -> None:
    """100 $ sotsangiz: 100 × 12 150 (NBU — eng qimmat sotib oladi)."""
    assert sell_currency(Decimal(100), USD_BOARD) == BankOffer(Decimal("1215000"), ("NBU",))


def test_buy_currency_cost_uses_cheapest_buying_price() -> None:
    """100 $ olish uchun: 100 × 12 240 (NBU va Hamkorbank teng)."""
    assert buy_currency_cost(Decimal(100), USD_BOARD) == BankOffer(
        Decimal("1224000"), ("NBU", "Hamkorbank"))


def test_buy_with_som() -> None:
    """1 000 000 so'mga: 1 000 000 / 12 240 = 81,70 $."""
    offer = buy_with_som(Decimal(1_000_000), USD_BOARD)
    assert cents(offer.value) == Decimal("81.70")
    assert offer.banks == ("NBU", "Hamkorbank")


def test_sell_for_som() -> None:
    """1 000 000 so'm olish uchun: 1 000 000 / 12 150 = 82,30 $."""
    offer = sell_for_som(Decimal(1_000_000), USD_BOARD)
    assert cents(offer.value) == Decimal("82.30")
    assert offer.banks == ("NBU",)


def test_buying_always_costs_more_than_selling_gives() -> None:
    """Bank foydasi: olish narxi sotish narxidan kichik bo'lmaydi (yo'nalish almashmagan)."""
    amount = Decimal(100)
    assert buy_currency_cost(amount, USD_BOARD).value >= sell_currency(amount, USD_BOARD).value
    som = Decimal(1_000_000)
    assert buy_with_som(som, USD_BOARD).value <= sell_for_som(som, USD_BOARD).value


def test_stale_rates_are_not_used() -> None:
    """Poytaxt eng arzon (12 230), lekin eskirgan: hisobga kirmaydi."""
    assert buy_currency_cost(Decimal(1), USD_BOARD).value == Decimal("12240")


def test_no_fresh_rates_gives_none() -> None:
    stale_only = board([stored("poytaxt", "Poytaxt bank", "12120", "12230", at(12, 9, 0))])
    assert stale_only.quotes                        # kurs bor, lekin eskirgan
    for calc in (sell_currency, buy_currency_cost, buy_with_som, sell_for_som):
        assert calc(Decimal(100), stale_only) is None


def test_no_rates_at_all_gives_none() -> None:
    for calc in (sell_currency, buy_currency_cost, buy_with_som, sell_for_som):
        assert calc(Decimal(100), board([])) is None


def test_three_banks_tie() -> None:
    rows = [stored(code, name, "12150", "12240", at(13, 14, 0))
            for code, name in (("a", "A"), ("b", "B"), ("c", "C"))]
    assert sell_currency(Decimal(1), board(rows)).banks == ("A", "B", "C")


def test_rouble_fractions_are_exact() -> None:
    """Decimal: kasr narxda ham aniq (float xatosi yo'q)."""
    rows = [stored("h", "Hamkorbank", "122.5", "148.3", at(13, 14, 0), "RUB")]
    rub = board(rows, "RUB")
    assert sell_currency(Decimal("1000"), rub).value == Decimal("122500.0")
    assert buy_currency_cost(Decimal("0.1"), rub).value == Decimal("14.83")
