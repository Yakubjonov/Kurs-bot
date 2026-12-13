"""bot/services/cbu_api.py uchun testlar.

Haqiqiy saytga murojaat qilinmaydi: _download soxta funksiyaga almashtiriladi.
"""

import asyncio
import time
from decimal import Decimal

import pytest

from bot.services import cbu_api
from bot.services.cbu_api import CbuApiError, fetch_rates

SAMPLE = [
    {"Ccy": "USD", "CcyNm_UZ": "AQSH dollari", "Nominal": "1", "Rate": "12000.50",
     "Diff": "10.5", "Date": "11.12.2026"},
    {"Ccy": "EUR", "CcyNm_UZ": "EVRO", "Nominal": "1", "Rate": "13000",
     "Diff": "-5", "Date": "11.12.2026"},
    {"Ccy": "RUB", "CcyNm_UZ": "Rossiya rubli", "Nominal": "10", "Rate": "1500",
     "Diff": "2", "Date": "11.12.2026"},
    {"Ccy": "GBP", "CcyNm_UZ": "Funt", "Nominal": "1", "Rate": "15000",
     "Diff": "0", "Date": "11.12.2026"},
]


class FakeDownload:
    """_download o'rniga: navbat bilan javob beradi yoki xato chiqaradi."""

    def __init__(self, *results: object) -> None:
        self.results = list(results)
        self.calls = 0

    async def __call__(self) -> list[dict]:
        self.calls += 1
        result = self.results.pop(0)
        if isinstance(result, Exception):
            raise result
        return result


@pytest.fixture(autouse=True)
def clean_cache(monkeypatch: pytest.MonkeyPatch) -> None:
    """Har bir test toza keshdan va kutishsiz boshlanadi."""
    monkeypatch.setattr(cbu_api, "_cache", None)
    monkeypatch.setattr(cbu_api, "RETRY_DELAY_SECONDS", 0)


def _use(monkeypatch: pytest.MonkeyPatch, fake: FakeDownload) -> FakeDownload:
    monkeypatch.setattr(cbu_api, "_download", fake)
    return fake


def _age_cache(seconds: float) -> None:
    """Keshni `seconds` soniya oldin saqlangandek qiladi."""
    saved_at, rates = cbu_api._cache
    cbu_api._cache = (time.monotonic() - seconds, rates)


def test_parses_rates_and_nominal(monkeypatch: pytest.MonkeyPatch) -> None:
    _use(monkeypatch, FakeDownload(SAMPLE))
    rates = asyncio.run(fetch_rates())

    assert list(rates) == ["USD", "EUR", "RUB"]  # boshqa valyutalar olinmaydi
    assert rates["USD"].per_unit == Decimal("12000.50")
    assert rates["RUB"].per_unit == Decimal("150")  # 1500 / Nominal 10
    assert rates["RUB"].diff_per_unit == Decimal("0.2")


def test_uses_cache(monkeypatch: pytest.MonkeyPatch) -> None:
    fake = _use(monkeypatch, FakeDownload(SAMPLE))
    asyncio.run(fetch_rates())
    asyncio.run(fetch_rates())
    assert fake.calls == 1


def test_retries_once(monkeypatch: pytest.MonkeyPatch) -> None:
    fake = _use(monkeypatch, FakeDownload(CbuApiError("timeout"), SAMPLE))
    rates = asyncio.run(fetch_rates())
    assert fake.calls == 2
    assert "USD" in rates


def test_raises_when_down_and_no_cache(monkeypatch: pytest.MonkeyPatch) -> None:
    _use(monkeypatch, FakeDownload(CbuApiError("1"), CbuApiError("2")))
    with pytest.raises(CbuApiError):
        asyncio.run(fetch_rates())


def test_uses_last_known_rates_when_down(monkeypatch: pytest.MonkeyPatch) -> None:
    _use(monkeypatch, FakeDownload(SAMPLE, CbuApiError("1"), CbuApiError("2")))
    first = asyncio.run(fetch_rates())
    _age_cache(2 * 60 * 60)  # 2 soat oldin: kesh eskirgan, lekin 24 soatdan yangi

    assert asyncio.run(fetch_rates()) == first


def test_cached_rates_never_downloads(monkeypatch: pytest.MonkeyPatch) -> None:
    fake = _use(monkeypatch, FakeDownload(SAMPLE))
    assert cbu_api.cached_rates() is None          # kesh bo'sh: internetga chiqmaydi
    assert fake.calls == 0

    rates = asyncio.run(fetch_rates())
    assert cbu_api.cached_rates() == rates
    _age_cache(2 * 60 * 60)                         # 2 soat: hali yaroqli
    assert cbu_api.cached_rates() == rates
    _age_cache(25 * 60 * 60)                        # 25 soat: eskirgan
    assert cbu_api.cached_rates() is None
    assert fake.calls == 1


def test_too_old_rates_are_not_used(monkeypatch: pytest.MonkeyPatch) -> None:
    _use(monkeypatch, FakeDownload(SAMPLE, CbuApiError("1"), CbuApiError("2")))
    asyncio.run(fetch_rates())
    _age_cache(25 * 60 * 60)  # 25 soat oldin

    with pytest.raises(CbuApiError):
        asyncio.run(fetch_rates())


def test_missing_currency_is_an_error(monkeypatch: pytest.MonkeyPatch) -> None:
    without_rub = [item for item in SAMPLE if item["Ccy"] != "RUB"]
    _use(monkeypatch, FakeDownload(without_rub))
    with pytest.raises(CbuApiError, match="RUB"):
        asyncio.run(fetch_rates())


def test_broken_item_is_an_error(monkeypatch: pytest.MonkeyPatch) -> None:
    broken = [dict(item) for item in SAMPLE]
    broken[0]["Rate"] = "not a number"
    _use(monkeypatch, FakeDownload(broken))
    with pytest.raises(CbuApiError):
        asyncio.run(fetch_rates())
