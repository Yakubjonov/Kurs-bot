"""bot/services/banks/base.py va sources.py uchun testlar (internetsiz)."""

import asyncio
import dataclasses
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from bot.services.banks.base import (
    BANKUZ,
    CURRENCIES,
    OPEN_DATA,
    PROVIDERS,
    TASHKENT,
    BankProvider,
    BankRate,
    BankResult,
    BankSource,
    Freshness,
    freshness,
    is_sane,
    sanity_problem,
)
from bot.services.banks.sources import BANKS

NOW = datetime(2026, 12, 13, 14, 30, tzinfo=TASHKENT)

# 11.0 dagi Markaziy bank kurslari (13.12.2026)
CBU_USD = Decimal("12185.77")
CBU_EUR = Decimal("13141.13")
CBU_RUB = Decimal("147.22")


def rate(buy: str, sell: str, currency: str = "USD", updated_at: datetime = NOW) -> BankRate:
    return BankRate(currency=currency, buy=Decimal(buy), sell=Decimal(sell), updated_at=updated_at)


# ---------- mantiqiy tekshiruv: haqiqiy kurslar (11.0) ----------

@pytest.mark.parametrize(
    ("buy", "sell", "currency", "cbu"),
    [
        ("12150", "12240", "USD", CBU_USD),   # NBU
        ("13040", "13250", "EUR", CBU_EUR),   # NBU
        ("120", "155", "RUB", CBU_RUB),       # NBU: buy CBU'dan -18,5%
        ("12130", "12240", "USD", CBU_USD),   # Hamkorbank
        ("12500", "13260", "EUR", CBU_EUR),   # Hamkorbank: oralig'i keng, lekin to'g'ri
        ("122", "148", "RUB", CBU_RUB),       # Hamkorbank
        ("12120", "12230", "USD", CBU_USD),   # Poytaxt
        ("12800", "13250", "EUR", CBU_EUR),   # Poytaxt
        ("110", "170", "RUB", CBU_RUB),       # Poytaxt (11.3): 1,55 baravar, buy CBU'dan -25%
    ],
)
def test_real_rates_are_accepted(buy: str, sell: str, currency: str, cbu: Decimal) -> None:
    assert is_sane(rate(buy, sell, currency), cbu)


def test_ipoteka_rub_is_rejected() -> None:
    """bank.uz'dagi Ipoteka RUB 50 / 150: xato kurs."""
    assert not is_sane(rate("50", "150", "RUB"), CBU_RUB)
    # CBU kursi bo'lmasa ham rad etiladi (sotish 3 baravar, chegara 2)
    assert not is_sane(rate("50", "150", "RUB"), None)


# ---------- aniq xatolar: tekshiruvning asosiy maqsadi ----------

def test_missing_zero_is_rejected() -> None:
    """USD sotib olish 12 130 o'rniga 1 213: nol yo'qolgan."""
    assert not is_sane(rate("1213", "12240"), CBU_USD)
    assert not is_sane(rate("1213", "12240"), None)   # CBU'siz ham: 10 baravar farq


def test_missing_zero_in_both_is_caught_by_cbu_check() -> None:
    """Ikkala kursda ham nol yo'qolsa, faqat CBU bilan solishtirish ushlaydi."""
    missing_zeros = rate("1213", "1224")
    assert not is_sane(missing_zeros, CBU_USD)
    assert is_sane(missing_zeros, None)               # cheklov: CBU kursi yo'q bo'lsa, o'tadi


def test_extra_zero_is_rejected() -> None:
    assert not is_sane(rate("121300", "122400"), CBU_USD)
    assert not is_sane(rate("12130", "122400"), None)


def test_swapped_columns_are_rejected() -> None:
    """Sotib olish va sotish joyi almashgan: 12 240 / 12 130."""
    assert not is_sane(rate("12240", "12130"), CBU_USD)
    assert not is_sane(rate("12240", "12130"), None)


# ---------- 1-shart: musbat ----------

@pytest.mark.parametrize(("buy", "sell"), [("0", "100"), ("-1", "100"), ("100", "0"), ("0", "0")])
def test_rejects_zero_or_negative(buy: str, sell: str) -> None:
    assert not is_sane(rate(buy, sell), None)


# ---------- 2-shart: sotish >= sotib olish ----------

def test_rejects_sell_below_buy() -> None:
    assert not is_sane(rate("12240", "12150"), CBU_USD)
    assert not is_sane(rate("12240", "12150"), None)


def test_accepts_sell_equal_to_buy() -> None:
    assert is_sane(rate("12200", "12200"), CBU_USD)


# ---------- 3-shart: sotish <= sotib olish * 2 ----------

def test_spread_limit_is_inclusive() -> None:
    assert is_sane(rate("100", "200"), None)
    assert not is_sane(rate("100", "200.01"), None)


# ---------- 4-shart: CBU kursidan ±35% ----------

def test_cbu_limits_are_inclusive() -> None:
    cbu = Decimal("10000")
    assert is_sane(rate("6500", "9000"), cbu)          # sotib olish aniq -35%
    assert is_sane(rate("9000", "13500"), cbu)         # sotish aniq +35%
    assert not is_sane(rate("6499.99", "9000"), cbu)   # sotib olish -35% dan past
    assert not is_sane(rate("9000", "13500.01"), cbu)  # sotish +35% dan yuqori


def test_both_buy_and_sell_are_checked_against_cbu() -> None:
    cbu = Decimal("10000")
    assert not is_sane(rate("6000", "9000"), cbu)    # faqat sotib olish chetda
    assert not is_sane(rate("11000", "14000"), cbu)  # faqat sotish chetda


def test_without_cbu_rate_the_cbu_check_is_skipped() -> None:
    far_from_cbu = rate("100", "120")
    assert is_sane(far_from_cbu, None)
    assert not is_sane(far_from_cbu, CBU_USD)


def test_sanity_problem_explains_the_reason() -> None:
    assert sanity_problem(rate("12150", "12240"), CBU_USD) is None
    assert "kichik" in sanity_problem(rate("12240", "12150"), None)
    assert "2 baravar" in sanity_problem(rate("100", "250"), None)
    assert "±35%" in sanity_problem(rate("100", "120"), CBU_USD)
    assert "USD" in sanity_problem(rate("0", "1"), None)


# ---------- eskirganlik ----------

@pytest.mark.parametrize(
    ("age", "expected"),
    [
        (timedelta(0), Freshness.FRESH),
        (timedelta(hours=24), Freshness.FRESH),                 # aniq 24 soat: hali yangi
        (timedelta(hours=24, seconds=1), Freshness.STALE),
        (timedelta(days=3), Freshness.STALE),                   # aniq 3 kun: hali ko'rsatiladi
        (timedelta(days=3, seconds=1), Freshness.EXPIRED),
        (timedelta(days=30), Freshness.EXPIRED),
        (timedelta(minutes=-5), Freshness.FRESH),               # bank soati biroz oldinda
    ],
)
def test_freshness_limits(age: timedelta, expected: Freshness) -> None:
    assert freshness(NOW - age, NOW) is expected


def test_freshness_works_across_time_zones() -> None:
    """Toshkent vaqtidagi kurs va UTC'dagi "hozir" to'g'ri solishtiriladi."""
    updated = datetime(2026, 12, 12, 9, 0, tzinfo=TASHKENT)       # Poytaxt, 11.0
    now_utc = datetime(2026, 12, 13, 9, 30, tzinfo=timezone.utc)  # = 14:30 Toshkent
    assert freshness(updated, now_utc) is Freshness.STALE           # 29,5 soat


def test_tashkent_is_utc_plus_5() -> None:
    assert TASHKENT.utcoffset(None) == timedelta(hours=5)


# ---------- banklar ro'yxati ----------

def test_bank_codes_are_unique() -> None:
    codes = [bank.code for bank in BANKS]
    assert len(codes) == len(set(codes))


def test_banks_use_known_providers_and_https() -> None:
    for bank in BANKS:
        assert bank.provider in PROVIDERS, bank
        assert bank.url.startswith("https://"), bank
        assert bank.name.strip(), bank


def test_chosen_banks() -> None:
    """11.1 qarori: bank.uz'dan NBU va Hamkorbank, ochiq ma'lumotdan Poytaxt; Ipoteka yo'q."""
    providers = {bank.code: bank.provider for bank in BANKS}
    assert providers == {"nbu": BANKUZ, "hamkorbank": BANKUZ, "poytaxt": OPEN_DATA}


def test_currencies() -> None:
    assert CURRENCIES == ("USD", "EUR", "RUB")


# ---------- turlar va interfeys ----------

def test_result_defaults_and_immutability() -> None:
    result = BankResult(bank=BANKS[0])
    assert result.rates == ()
    assert result.error is None
    with pytest.raises(dataclasses.FrozenInstanceError):
        result.error = "xato"  # type: ignore[misc]


class FakeProvider:
    """Interfeysga mos soxta provayder: har bir bankka bitta kurs qaytaradi."""

    async def fetch(self, banks: list[BankSource]) -> list[BankResult]:
        return [BankResult(bank=bank, rates=(rate("12150", "12240"),)) for bank in banks]


def test_fake_provider_matches_interface() -> None:
    provider = FakeProvider()
    assert isinstance(provider, BankProvider)

    results = asyncio.run(provider.fetch(BANKS))
    assert [result.bank for result in results] == BANKS
    assert all(result.error is None for result in results)


def test_object_without_fetch_is_not_a_provider() -> None:
    assert not isinstance(object(), BankProvider)
