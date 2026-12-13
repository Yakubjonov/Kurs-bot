"""bot/services/banks/bankuz.py uchun testlar.

Internetga murojaat qilinmaydi:
- parser fixture'lar bilan: tests/fixtures/banks/bankuz_*.html (bank.uz sahifalarining
  bir qismi, 2026-12-13 14:43 da olingan; kelib chiqishi: README.md);
- Crawl-delay soxta soat va soxta `sleep` bilan (haqiqiy kutish yo'q);
- "sayt ishlamasa" holatlari 127.0.0.1 dagi soxta server bilan.
"""

import asyncio
from datetime import datetime
from decimal import Decimal
from pathlib import Path

import aiohttp
import pytest
from aiohttp import web

from bot.services.banks import bankuz
from bot.services.banks.base import BANKUZ, TASHKENT, BankProvider, BankSource
from bot.services.banks.bankuz import BankUzError, BankUzProvider, parse_bankuz
from bot.services.banks.sources import BANKS
from tests.http_server import local_server

FIXTURES = Path(__file__).parent / "fixtures" / "banks"
NBU = next(bank for bank in BANKS if bank.code == "nbu")
HAMKOR = next(bank for bank in BANKS if bank.code == "hamkorbank")


def fixture(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


def summary(rates) -> list[tuple[str, Decimal, Decimal]]:
    return [(rate.currency, rate.buy, rate.sell) for rate in rates]


def row(code: str, buy: str, sell: str, when: str = "13.12.2026 14:31", units: str = "1") -> str:
    """bank.uz jadvalidagi bitta qator (haqiqiy sahifadagi kabi)."""
    return f"""
    <div class="row">
        <div class="col-2"><span class="medium-text"> Код</span>
            <a href="/currency/x"><span class="medium-text">
                <span class="country-flag flag-xx"></span>
                {code}                </span></a>
        </div>
        <div class="col-1"><span class="medium-text"> Единиц</span><span class="medium-text"> {units} </span></div>
        <div class="col-2"><span class="medium-text"> Валюта</span><a href="/currency/x"> <span class="medium-text"> Nomi </span></a></div>
        <div class="col-2"><span class="medium-text"> Покупка</span><span class="medium-text">  {buy} </span></div>
        <div class="col-2"><span class="medium-text"> Продажа</span><span class="medium-text">{sell}</span> </div>
        <div class="col-3"><span class="medium-text"> Время обновления</span><span class="green-date"> {when} </span></div>
    </div>"""


def page(*rows: str, after: str = "") -> str:
    """Sahifa: sarlavha qatori + berilgan qatorlar, keyin `after` (boshqa bloklar)."""
    header = '<div class="row"><div class="col-1"> <span class="medium-text"> Код</span></div></div>'
    return (f'<html><body><div class="table-kurs"><div class="col">{header}{"".join(rows)}'
            f'</div></div>{after}</body></html>')


# ---------- parser: haqiqiy sahifalar ----------

def test_parses_real_nbu_page() -> None:
    """NBU jadvali EUR bilan boshlanadi va KZT, GBP, CHF, JPY, CNY ham bor."""
    rates = parse_bankuz(fixture("bankuz_nbu.html"))

    assert summary(rates) == [
        ("USD", Decimal("12150"), Decimal("12240")),
        ("EUR", Decimal("13040"), Decimal("13250")),
        ("RUB", Decimal("120"), Decimal("155")),
    ]
    assert {rate.updated_at for rate in rates} == {datetime(2026, 12, 13, 14, 31, tzinfo=TASHKENT)}


def test_parses_real_hamkorbank_page() -> None:
    rates = parse_bankuz(fixture("bankuz_hamkorbank.html"))

    assert summary(rates) == [
        ("USD", Decimal("12130"), Decimal("12240")),
        ("EUR", Decimal("12500"), Decimal("13260")),
        ("RUB", Decimal("122"), Decimal("148")),
    ]
    assert {rate.updated_at for rate in rates} == {datetime(2026, 12, 13, 14, 36, tzinfo=TASHKENT)}


def test_real_page_contains_other_banks_that_are_ignored() -> None:
    """Fixture'da boshqa banklar (Infinbank 12 170 va h.k.) va "BRB" nomi bor: ular olinmaydi."""
    text = fixture("bankuz_nbu.html")
    assert "Infinbank" in text and "BRB" in text and "12 170" in text
    usd = parse_bankuz(text)[0]
    assert (usd.buy, usd.sell) == (Decimal("12150"), Decimal("12240"))


# ---------- parser: sun'iy sahifalar ----------

def test_only_bank_table_is_read_not_best_rates_block() -> None:
    """Jadvalda faqat GBP; keyingi "eng yaxshi kurslar" blokida USD qatori bor — olinmaydi."""
    other_banks = f'<div class="bank-contacts">{row("USD", "12170", "12200")}</div>'
    with pytest.raises(BankUzError, match="USD, EUR yoki RUB topilmadi"):
        parse_bankuz(page(row("GBP", "15000", "16500"), after=other_banks))


def test_table_ends_at_tab_content_too() -> None:
    tabs = f'<div class="tab-content">{row("EUR", "1", "2")}</div>'
    rates = parse_bankuz(page(row("USD", "12150", "12240"), after=tabs))
    assert [rate.currency for rate in rates] == ["USD"]


def test_units_are_divided() -> None:
    """Kurs 10 birlik uchun berilsa, 1 birlikka bo'linadi."""
    (rub,) = parse_bankuz(page(row("RUB", "1 200", "1 550", units="10")))
    assert (rub.buy, rub.sell) == (Decimal("120"), Decimal("155"))


@pytest.mark.parametrize(
    ("buy", "sell", "when"),
    [
        ("", "12240", "13.12.2026 14:31"),
        ("12150", "-", "13.12.2026 14:31"),
        ("n/a", "12240", "13.12.2026 14:31"),
        ("12150", "12240", "bugun 14:31"),
        ("12150", "12240", ""),
    ],
)
def test_incomplete_row_is_skipped(buy: str, sell: str, when: str) -> None:
    rates = parse_bankuz(page(row("USD", buy, sell, when), row("EUR", "13040", "13250")))
    assert [rate.currency for rate in rates] == ["EUR"]


def test_first_row_wins_for_same_currency() -> None:
    (usd,) = parse_bankuz(page(row("USD", "12150", "12240"), row("USD", "1", "2")))
    assert usd.buy == Decimal("12150")


def test_html_entities_and_nbsp_in_numbers() -> None:
    (usd,) = parse_bankuz(page(row("USD", "12&nbsp;150", "12\xa0240")))
    assert (usd.buy, usd.sell) == (Decimal("12150"), Decimal("12240"))


def test_no_table_raises_clear_error() -> None:
    """Fixture izohida 'class="table-kurs"' matni bor: u jadval deb hisoblanmasligi kerak."""
    text = fixture("bankuz_no_table.html")
    assert 'class="table-kurs"' in text
    with pytest.raises(BankUzError, match="kurs jadvali topilmadi"):
        parse_bankuz(text)


def test_empty_table_raises_clear_error() -> None:
    with pytest.raises(BankUzError, match="topilmadi"):
        parse_bankuz(page())


# ---------- provayder (yuklab olish soxta) ----------

class FakeTime:
    """Soxta soat: sleep() vaqtni darhol oldinga suradi, haqiqiy kutish yo'q."""

    def __init__(self) -> None:
        self.now = 0.0
        self.sleeps: list[float] = []

    def clock(self) -> float:
        return self.now

    async def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds


class FakeDownload:
    """_download o'rniga: manzil -> sahifa yoki xato; har so'rov `duration` soniya oladi."""

    def __init__(self, fake_time: FakeTime, responses: dict[str, object], duration: float = 1.0) -> None:
        self.time = fake_time
        self.responses = responses
        self.duration = duration
        self.starts: list[float] = []
        self.ends: list[float] = []

    async def __call__(self, url: str) -> str:
        self.starts.append(self.time.now)
        self.time.now += self.duration
        self.ends.append(self.time.now)
        result = self.responses[url]
        if isinstance(result, Exception):
            raise result
        return result


def make_provider(monkeypatch: pytest.MonkeyPatch, responses: dict[str, object]):
    fake_time = FakeTime()
    download = FakeDownload(fake_time, responses)
    monkeypatch.setattr(bankuz, "_download", download)
    provider = BankUzProvider(clock=fake_time.clock, sleep=fake_time.sleep)
    return provider, fake_time, download


def test_provider_matches_interface() -> None:
    assert isinstance(BankUzProvider(), BankProvider)


def test_provider_returns_rates_in_order(monkeypatch: pytest.MonkeyPatch) -> None:
    provider, _, _ = make_provider(monkeypatch, {
        NBU.url: fixture("bankuz_nbu.html"),
        HAMKOR.url: fixture("bankuz_hamkorbank.html"),
    })
    nbu, hamkor = asyncio.run(provider.fetch([NBU, HAMKOR]))

    assert (nbu.bank, hamkor.bank) == (NBU, HAMKOR)
    assert nbu.error is None and nbu.rates[0].buy == Decimal("12150")
    assert hamkor.error is None and hamkor.rates[0].buy == Decimal("12130")


def test_site_error_becomes_result_error(monkeypatch: pytest.MonkeyPatch, caplog) -> None:
    provider, _, _ = make_provider(monkeypatch, {NBU.url: BankUzError("sayt HTTP 503 qaytardi")})
    (result,) = asyncio.run(provider.fetch([NBU]))
    assert result.rates == () and result.error == "sayt HTTP 503 qaytardi"
    assert "NBU" in caplog.text and "HTTP 503" in caplog.text


def test_changed_page_becomes_result_error(monkeypatch: pytest.MonkeyPatch) -> None:
    provider, _, _ = make_provider(monkeypatch, {NBU.url: fixture("bankuz_no_table.html")})
    (result,) = asyncio.run(provider.fetch([NBU]))
    assert result.rates == () and "kurs jadvali topilmadi" in result.error


def test_unexpected_exception_does_not_crash(monkeypatch: pytest.MonkeyPatch) -> None:
    provider, _, _ = make_provider(monkeypatch, {NBU.url: RuntimeError("bug")})
    (result,) = asyncio.run(provider.fetch([NBU]))
    assert result.error == "kutilmagan xato: RuntimeError"


def test_one_failing_bank_does_not_affect_others(monkeypatch: pytest.MonkeyPatch) -> None:
    provider, _, _ = make_provider(monkeypatch, {
        NBU.url: BankUzError("saytga ulanib bo'lmadi: ClientConnectorError"),
        HAMKOR.url: fixture("bankuz_hamkorbank.html"),
    })
    nbu, hamkor = asyncio.run(provider.fetch([NBU, HAMKOR]))
    assert nbu.error and not nbu.rates
    assert hamkor.error is None and len(hamkor.rates) == 3


# ---------- Crawl-delay: so'rovlar orasida kamida 3 soniya ----------

def three_banks() -> list[BankSource]:
    return [BankSource(f"b{i}", f"Bank {i}", BANKUZ, f"https://bank.uz/currency/bank/b{i}") for i in range(3)]


def test_waits_at_least_3_seconds_between_requests(monkeypatch: pytest.MonkeyPatch) -> None:
    banks = three_banks()
    provider, fake_time, download = make_provider(
        monkeypatch, {bank.url: fixture("bankuz_nbu.html") for bank in banks})

    asyncio.run(provider.fetch(banks))

    assert fake_time.sleeps == [3.0, 3.0]                    # birinchi so'rovdan oldin kutilmaydi
    gaps = [start - end for start, end in zip(download.starts[1:], download.ends)]
    assert all(gap >= 3.0 for gap in gaps)


def test_failed_request_also_counts(monkeypatch: pytest.MonkeyPatch) -> None:
    banks = three_banks()[:2]
    provider, fake_time, _ = make_provider(monkeypatch, {
        banks[0].url: BankUzError("sayt HTTP 500 qaytardi"),
        banks[1].url: fixture("bankuz_nbu.html"),
    })
    asyncio.run(provider.fetch(banks))
    assert fake_time.sleeps == [3.0]


def test_delay_also_applies_between_fetch_calls(monkeypatch: pytest.MonkeyPatch) -> None:
    provider, fake_time, _ = make_provider(monkeypatch, {NBU.url: fixture("bankuz_nbu.html")})

    async def run() -> None:
        await provider.fetch([NBU])
        fake_time.now += 1.0                 # 1 soniyadan keyin yana: 2 soniya kutadi
        await provider.fetch([NBU])
        fake_time.now += 10.0                # 10 soniyadan keyin: kutmaydi
        await provider.fetch([NBU])

    asyncio.run(run())
    assert fake_time.sleeps == [2.0]


def test_concurrent_fetch_calls_wait_for_each_other(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ikki fetch bir vaqtda chaqirilsa ham, so'rovlar navbat bilan va pauza bilan ketadi."""
    provider, fake_time, download = make_provider(
        monkeypatch, {NBU.url: fixture("bankuz_nbu.html"), HAMKOR.url: fixture("bankuz_hamkorbank.html")})

    async def run() -> None:
        await asyncio.gather(provider.fetch([NBU]), provider.fetch([HAMKOR]))

    asyncio.run(run())
    assert fake_time.sleeps == [3.0]
    assert download.starts[1] - download.ends[0] >= 3.0


# ---------- yuklab olish: shu kompyuterdagi soxta server bilan ----------

def download_from(handler) -> str:
    async def run() -> str:
        async with local_server(handler) as url:
            return await bankuz._download(url)
    return asyncio.run(run())


def test_download_real_http_response() -> None:
    body = fixture("bankuz_nbu.html")

    async def handler(request: web.Request) -> web.Response:
        assert request.headers["User-Agent"] == "KursBot/1.0"
        return web.Response(text=body, content_type="text/html")

    assert parse_bankuz(download_from(handler))[0].buy == Decimal("12150")


@pytest.mark.parametrize("status", [403, 404, 500, 503])
def test_download_http_error(status: int) -> None:
    async def handler(request: web.Request) -> web.Response:
        return web.Response(status=status, text="xato")

    with pytest.raises(BankUzError, match=f"HTTP {status}"):
        download_from(handler)


def test_download_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(bankuz, "TIMEOUT", aiohttp.ClientTimeout(total=0.2))

    async def handler(request: web.Request) -> web.Response:
        await asyncio.sleep(1)
        return web.Response(text="kech")

    with pytest.raises(BankUzError, match="javob bermadi"):
        download_from(handler)


def test_provider_end_to_end_with_local_server() -> None:
    """Haqiqiy HTTP + parser + pauza (pauza 0: test tez bo'lsin)."""
    async def ok(request: web.Request) -> web.Response:
        return web.Response(text=fixture("bankuz_hamkorbank.html"), content_type="text/html")

    async def changed(request: web.Request) -> web.Response:
        return web.Response(text=fixture("bankuz_no_table.html"), content_type="text/html")

    async def run():
        async with local_server(ok) as ok_url, local_server(changed) as changed_url:
            banks = [BankSource("ok", "OK", BANKUZ, ok_url), BankSource("new", "New", BANKUZ, changed_url)]
            return await BankUzProvider(delay=0).fetch(banks)

    ok_result, changed_result = asyncio.run(run())
    assert ok_result.error is None and len(ok_result.rates) == 3
    assert changed_result.rates == () and "kurs jadvali topilmadi" in changed_result.error
