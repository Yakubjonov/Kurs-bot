"""bot/services/banks/open_data.py uchun testlar.

Internetga murojaat qilinmaydi:
- parser fixture'lar bilan sinaladi: tests/fixtures/banks/ (kelib chiqishi: README.md;
  poytaxt_rates.json — Poytaxt'ning haqiqiy javobi, 2026-12-13 14:33 da olingan);
- "sayt ishlamasa" holatlari shu kompyuterda (127.0.0.1) ochiladigan soxta server bilan.
"""

import asyncio
import contextlib
import json
import socket
from collections.abc import AsyncIterator, Awaitable, Callable
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

import aiohttp
import pytest
from aiohttp import web

from bot.services.banks import open_data
from bot.services.banks.base import OPEN_DATA, TASHKENT, BankProvider, BankSource
from bot.services.banks.open_data import OpenDataError, OpenDataProvider, parse_open_data
from bot.services.banks.sources import BANKS

FIXTURES = Path(__file__).parent / "fixtures" / "banks"
POYTAXT = next(bank for bank in BANKS if bank.code == "poytaxt")


def load(name: str) -> object:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def row(currency: str = "USD", buy: str = "12120", sell: str = "12230",
        channel: str = "BANK", when: str = "12.12.2026 09:00:00") -> dict:
    return {"G1": when, "G2": channel, "G3": currency, "G4": buy, "G5": sell}


def summary(rates) -> list[tuple[str, Decimal, Decimal]]:
    return [(rate.currency, rate.buy, rate.sell) for rate in rates]


# ---------- parser: haqiqiy javob ----------

def test_parses_real_poytaxt_response() -> None:
    rates = parse_open_data(load("poytaxt_rates.json"))

    assert summary(rates) == [
        ("USD", Decimal("12120"), Decimal("12230")),
        ("EUR", Decimal("12800"), Decimal("13250")),
        ("RUB", Decimal("110"), Decimal("170")),
    ]
    for rate in rates:
        assert rate.updated_at == datetime(2026, 12, 12, 9, 0, tzinfo=TASHKENT)
        assert rate.updated_at.utcoffset() == timedelta(hours=5)


def test_uses_cash_channel_only() -> None:
    """Haqiqiy javobda APP USD sotish 12 220, ATM USD sotib olish 11 500; kassada 12 120 / 12 230."""
    usd = parse_open_data(load("poytaxt_rates.json"))[0]
    assert (usd.buy, usd.sell) == (Decimal("12120"), Decimal("12230"))


def test_skips_blank_values_other_channels_and_currencies() -> None:
    """EUR sotib olish "", RUB sotish "-": o'tkazib yuboriladi (APP qatorlari o'rnini bosmaydi)."""
    rates = parse_open_data(load("open_data_blanks.json"))
    assert summary(rates) == [("USD", Decimal("12130"), Decimal("12240"))]


def test_latest_row_wins_for_same_currency() -> None:
    data = [
        row(sell="12230", when="12.12.2026 09:00:00"),
        row(sell="12250", when="13.12.2026 09:00:00"),
        row(sell="12200", when="11.12.2026 09:00:00"),
    ]
    (usd,) = parse_open_data(data)
    assert usd.sell == Decimal("12250")
    assert usd.updated_at == datetime(2026, 12, 13, 9, 0, tzinfo=TASHKENT)


def test_result_is_in_standard_currency_order() -> None:
    data = [row("RUB", "120", "150"), row("USD"), row("EUR", "12800", "13250")]
    assert [rate.currency for rate in parse_open_data(data)] == ["USD", "EUR", "RUB"]


def test_skips_row_with_bad_date_but_keeps_others() -> None:
    data = [row("USD", when="12/12/2026"), row("EUR", "12800", "13250")]
    assert [rate.currency for rate in parse_open_data(data)] == ["EUR"]


@pytest.mark.parametrize(
    ("buy", "sell", "expected"),
    [
        ("12 120", "12 230", (Decimal("12120"), Decimal("12230"))),
        ("12120,50", "12230.75", (Decimal("12120.50"), Decimal("12230.75"))),
        (12120, 12230, (Decimal("12120"), Decimal("12230"))),    # son sifatida kelsa ham
    ],
)
def test_amount_formats(buy, sell, expected) -> None:
    (usd,) = parse_open_data([{"G1": "12.12.2026 09:00:00", "G2": "BANK", "G3": "usd", "G4": buy, "G5": sell}])
    assert (usd.buy, usd.sell) == expected


def test_not_a_number_is_skipped() -> None:
    """Son o'rnida matn: o'sha valyuta o'tkazib yuboriladi, boshqalari qoladi."""
    rates = parse_open_data([row(buy="n/a"), row("EUR", "12800", "13250")])
    assert [rate.currency for rate in rates] == ["EUR"]


# ---------- parser: format o'zgargan ----------

@pytest.mark.parametrize(
    ("data", "message"),
    [
        ({"rates": []}, "ro'yxat o'rniga dict"),
        ("text", "ro'yxat o'rniga str"),
        (None, "ro'yxat o'rniga NoneType"),
        ([], "G1..G5"),
        ([{"date": "12.12.2026", "currency": "USD", "buy": "1", "sell": "2"}], "G1..G5"),
        ([["12.12.2026", "BANK", "USD", "1", "2"]], "G1..G5"),
    ],
)
def test_changed_format_raises_clear_error(data: object, message: str) -> None:
    with pytest.raises(OpenDataError, match="kutilmagan format") as info:
        parse_open_data(data)
    assert message in str(info.value)


def test_no_cash_rates_raises_clear_error() -> None:
    data = [row(channel="APP"), row("GBP"), row("EUR", buy="-")]
    with pytest.raises(OpenDataError, match="kassa kursi yo'q"):
        parse_open_data(data)


# ---------- provayder (yuklab olish soxta) ----------

class FakeDownload:
    """_download o'rniga: manzil -> javob yoki xato."""

    def __init__(self, responses: dict[str, object]) -> None:
        self.responses = responses
        self.urls: list[str] = []

    async def __call__(self, url: str) -> object:
        self.urls.append(url)
        result = self.responses[url]
        if isinstance(result, Exception):
            raise result
        return result


def fetch(monkeypatch: pytest.MonkeyPatch, banks: list[BankSource], responses: dict[str, object]):
    monkeypatch.setattr(open_data, "_download", FakeDownload(responses))
    return asyncio.run(OpenDataProvider().fetch(banks))


def test_provider_matches_interface() -> None:
    assert isinstance(OpenDataProvider(), BankProvider)


def test_provider_returns_rates(monkeypatch: pytest.MonkeyPatch) -> None:
    (result,) = fetch(monkeypatch, [POYTAXT], {POYTAXT.url: load("poytaxt_rates.json")})
    assert result.bank == POYTAXT
    assert result.error is None
    assert [rate.currency for rate in result.rates] == ["USD", "EUR", "RUB"]


def test_site_error_becomes_result_error(monkeypatch: pytest.MonkeyPatch, caplog) -> None:
    (result,) = fetch(monkeypatch, [POYTAXT], {POYTAXT.url: OpenDataError("sayt HTTP 500 qaytardi")})
    assert result.rates == ()
    assert result.error == "sayt HTTP 500 qaytardi"
    assert "Poytaxt bank" in caplog.text and "HTTP 500" in caplog.text


def test_changed_format_becomes_result_error(monkeypatch: pytest.MonkeyPatch) -> None:
    (result,) = fetch(monkeypatch, [POYTAXT], {POYTAXT.url: {"version": 2, "items": []}})
    assert result.rates == ()
    assert "kutilmagan format" in result.error


def test_unexpected_exception_does_not_crash(monkeypatch: pytest.MonkeyPatch) -> None:
    (result,) = fetch(monkeypatch, [POYTAXT], {POYTAXT.url: RuntimeError("bug")})
    assert result.error == "kutilmagan xato: RuntimeError"


def test_one_failing_bank_does_not_affect_others(monkeypatch: pytest.MonkeyPatch) -> None:
    broken = BankSource("broken", "Broken bank", OPEN_DATA, "https://broken.example/json/")
    other = BankSource("other", "Other bank", OPEN_DATA, "https://other.example/json/")
    results = fetch(monkeypatch, [broken, POYTAXT, other], {
        broken.url: OpenDataError("saytga ulanib bo'lmadi: ClientConnectorError"),
        POYTAXT.url: load("poytaxt_rates.json"),
        other.url: load("open_data_blanks.json"),
    })

    assert [result.bank for result in results] == [broken, POYTAXT, other]  # tartib saqlanadi
    assert results[0].error and not results[0].rates
    assert results[1].error is None and len(results[1].rates) == 3
    assert results[2].error is None and len(results[2].rates) == 1


def test_empty_bank_list() -> None:
    assert asyncio.run(OpenDataProvider().fetch([])) == []


# ---------- yuklab olish: shu kompyuterdagi soxta server bilan ----------

Handler = Callable[[web.Request], Awaitable[web.StreamResponse]]


@contextlib.asynccontextmanager
async def local_server(handler: Handler) -> AsyncIterator[str]:
    """127.0.0.1 da vaqtinchalik server ochadi va uning manzilini beradi."""
    app = web.Application()
    app.router.add_get("/rates/json/", handler)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)  # 0: bo'sh port tanlansin
    await site.start()
    host, port = runner.addresses[0][:2]
    try:
        yield f"http://{host}:{port}/rates/json/"
    finally:
        await runner.cleanup()


def download_from(handler: Handler) -> object:
    async def run() -> object:
        async with local_server(handler) as url:
            return await open_data._download(url)
    return asyncio.run(run())


def test_download_real_http_response() -> None:
    body = (FIXTURES / "poytaxt_rates.json").read_bytes()

    async def handler(request: web.Request) -> web.Response:
        assert request.headers["User-Agent"] == "KursBot/1.0"
        return web.Response(body=body, content_type="text/json")  # Poytaxt aynan shunday qaytaradi

    assert download_from(handler) == load("poytaxt_rates.json")


def test_download_http_error() -> None:
    async def handler(request: web.Request) -> web.Response:
        return web.Response(status=500, text="Internal Server Error")

    with pytest.raises(OpenDataError, match="HTTP 500"):
        download_from(handler)


def test_download_html_instead_of_json() -> None:
    async def handler(request: web.Request) -> web.Response:
        return web.Response(text="<html>Texnik ishlar</html>", content_type="text/html")

    with pytest.raises(OpenDataError, match="JSON emas"):
        download_from(handler)


def test_download_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(open_data, "TIMEOUT", aiohttp.ClientTimeout(total=0.2))

    async def handler(request: web.Request) -> web.Response:
        await asyncio.sleep(1)   # chegaradan (0,2 s) ancha uzoq
        return web.json_response([])

    with pytest.raises(OpenDataError, match="javob bermadi"):
        download_from(handler)


def test_download_connection_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """Server yo'q (port yopiq): ulanish xatosi yoki vaqt tugashi, ikkalasi ham tushunarli.

    Windows yopiq portga ~2 soniya qayta urinadi, shuning uchun chegara 1 soniya.
    """
    monkeypatch.setattr(open_data, "TIMEOUT", aiohttp.ClientTimeout(total=1))
    with socket.socket() as sock:   # bo'sh portni topib, darhol yopamiz
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    with pytest.raises(OpenDataError, match="ulanib bo'lmadi|javob bermadi"):
        asyncio.run(open_data._download(f"http://127.0.0.1:{port}/rates/json/"))


def test_provider_end_to_end_with_local_server() -> None:
    """Provayder + haqiqiy HTTP + parser: bir bank ishlaydi, ikkinchisi 500 qaytaradi."""
    body = (FIXTURES / "poytaxt_rates.json").read_bytes()

    async def ok(request: web.Request) -> web.Response:
        return web.Response(body=body, content_type="text/json")

    async def broken(request: web.Request) -> web.Response:
        return web.Response(status=503)

    async def run():
        async with local_server(ok) as ok_url, local_server(broken) as broken_url:
            banks = [
                BankSource("ok", "OK bank", OPEN_DATA, ok_url),
                BankSource("down", "Down bank", OPEN_DATA, broken_url),
            ]
            return await OpenDataProvider().fetch(banks)

    ok_result, down_result = asyncio.run(run())
    assert ok_result.error is None and len(ok_result.rates) == 3
    assert down_result.rates == () and down_result.error == "sayt HTTP 503 qaytardi"
