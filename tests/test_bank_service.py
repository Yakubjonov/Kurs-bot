"""bot/services/banks/service.py uchun testlar.

Haqiqiy SQLite bazasi (vaqtinchalik papkada), soxta provayderlar, soxta soat va
soxta CBU kursi: internetga murojaat yo'q, kutish yo'q.
"""

import asyncio
from collections.abc import Awaitable, Callable
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

import pytest

from bot.db.banks import BankRepository
from bot.db.database import Database
from bot.services.banks.base import (
    BANKUZ,
    OPEN_DATA,
    TASHKENT,
    BankRate,
    BankResult,
    BankSource,
    Freshness,
)
from bot.services.banks.service import BankRatesService, customer_prices
from bot.services.cbu_api import CbuApiError

NBU = BankSource("nbu", "NBU", BANKUZ, "https://bank.uz/currency/bank/nbu")
HAMKOR = BankSource("hamkorbank", "Hamkorbank", BANKUZ, "https://bank.uz/currency/bank/hamkorbank")
POYTAXT = BankSource("poytaxt", "Poytaxt bank", OPEN_DATA, "https://poytaxtbank.uz/json/")
BANKS = [NBU, HAMKOR, POYTAXT]

START = datetime(2026, 12, 13, 9, 30, tzinfo=timezone.utc)          # = 14:30 Toshkent
CBU = {"USD": Decimal("12185.77"), "EUR": Decimal("13141.13"), "RUB": Decimal("147.22")}


def rate(currency: str, buy: str, sell: str, updated_at: datetime | None = None) -> BankRate:
    return BankRate(currency, Decimal(buy), Decimal(sell), updated_at or START.astimezone(TASHKENT))


def usd(buy: str = "12150", sell: str = "12240", updated_at: datetime | None = None) -> tuple[BankRate, ...]:
    return (rate("USD", buy, sell, updated_at),)


class Clock:
    def __init__(self) -> None:
        self.now = START

    def __call__(self) -> datetime:
        return self.now

    def advance(self, **kwargs) -> None:
        self.now += timedelta(**kwargs)


class FakeProvider:
    """Javoblar: bank kodi -> kurslar (tuple) yoki xato matni (str) yoki Exception."""

    def __init__(self, answers: dict[str, object]) -> None:
        self.answers = answers
        self.calls: list[list[str]] = []

    async def fetch(self, banks: list[BankSource]) -> list[BankResult]:
        self.calls.append([bank.code for bank in banks])
        results = []
        for bank in banks:
            answer = self.answers[bank.code]
            if isinstance(answer, Exception):
                raise answer
            if isinstance(answer, str):
                results.append(BankResult(bank=bank, error=answer))
            else:
                results.append(BankResult(bank=bank, rates=answer))
        return results


class Env:
    """Test muhiti: xizmat, provayderlar, soat."""

    def __init__(self, db: Database, answers: dict[str, object], cbu=None) -> None:
        self.clock = Clock()
        self.bankuz = FakeProvider(answers)
        self.open_data = FakeProvider(answers)
        self.cbu_calls = 0

        async def cbu_rates() -> dict[str, Decimal]:
            self.cbu_calls += 1
            if isinstance(cbu, Exception):
                raise cbu
            return CBU if cbu is None else cbu

        self.service = BankRatesService(
            BankRepository(db),
            banks=BANKS,
            providers={BANKUZ: self.bankuz, OPEN_DATA: self.open_data},
            cbu_rates=cbu_rates,
            now=self.clock,
        )

    @property
    def calls(self) -> list[list[str]]:
        return self.bankuz.calls + self.open_data.calls


def run(tmp_path: Path, answers: dict[str, object], scenario: Callable[[Env], Awaitable[None]],
        cbu=None) -> None:
    async def main() -> None:
        db = await Database.connect(tmp_path / "k.db")
        try:
            env = Env(db, answers, cbu)
            await env.service.prepare()
            await scenario(env)
        finally:
            await db.close()
    asyncio.run(main())


ALL_OK = {"nbu": usd("12150", "12240"), "hamkorbank": usd("12130", "12240"), "poytaxt": usd("12120", "12230")}


# ---------- yangilash ----------

def test_first_refresh_updates_all_banks(tmp_path: Path, caplog) -> None:
    caplog.set_level("INFO")

    async def scenario(env: Env) -> None:
        report = await env.service.refresh_due()
        assert report.updated == ("nbu", "hamkorbank", "poytaxt") and report.failed == ()
        assert env.bankuz.calls == [["nbu", "hamkorbank"]]     # har provayder o'z banklarini oladi
        assert env.open_data.calls == [["poytaxt"]]
        board = await env.service.get("USD")
        # "Olish" narxi bo'yicha: Poytaxt 12 230, NBU va Hamkorbank 12 240 (teng: sources.py tartibi)
        assert [q.bank_code for q in board.quotes] == ["poytaxt", "nbu", "hamkorbank"]

    run(tmp_path, ALL_OK, scenario)
    assert "Bank kurslari yangilandi: 3/3" in caplog.text


def test_nothing_is_fetched_within_30_minutes(tmp_path: Path) -> None:
    async def scenario(env: Env) -> None:
        await env.service.refresh_due()
        env.clock.advance(minutes=29)
        report = await env.service.refresh_due()
        assert report.attempted == 0
        assert len(env.calls) == 2                 # faqat birinchi yangilashdagi 2 ta chaqiruv
        assert env.cbu_calls == 1                  # CBU ham qayta so'ralmaydi

        env.clock.advance(minutes=1)               # 30 daqiqa o'tdi
        report = await env.service.refresh_due()
        assert report.updated == ("nbu", "hamkorbank", "poytaxt")

    run(tmp_path, ALL_OK, scenario)


def test_first_refresh_after_restart_is_immediate(tmp_path: Path) -> None:
    """Bot qayta ishga tushsa, bazadagi kurslar yangi bo'lsa ham birinchi yangilash bajariladi."""
    async def scenario(env: Env) -> None:
        await env.service.refresh_due()
        env.clock.advance(minutes=5)
        restarted = BankRatesService(env.service._repo, banks=BANKS,
                                     providers={BANKUZ: env.bankuz, OPEN_DATA: env.open_data},
                                     cbu_rates=env.service._cbu_rates, now=env.clock)
        report = await restarted.refresh_due()
        assert report.attempted == 3

    run(tmp_path, ALL_OK, scenario)


def test_one_failing_bank_does_not_stop_others(tmp_path: Path, caplog) -> None:
    answers = {**ALL_OK, "nbu": "sayt HTTP 503 qaytardi"}

    async def scenario(env: Env) -> None:
        report = await env.service.refresh_due()
        assert report.updated == ("hamkorbank", "poytaxt") and report.failed == ("nbu",)
        board = await env.service.get("USD")
        assert [q.bank_code for q in board.quotes] == ["poytaxt", "hamkorbank"]

    run(tmp_path, answers, scenario)
    assert "Bank kurslari yangilandi: 2/3 (xato: NBU)" in caplog.text


def test_failed_bank_is_retried_after_5_minutes(tmp_path: Path) -> None:
    answers = {**ALL_OK, "nbu": "sayt HTTP 503 qaytardi"}

    async def scenario(env: Env) -> None:
        await env.service.refresh_due()

        env.clock.advance(minutes=4)
        assert (await env.service.refresh_due()).attempted == 0     # hali 5 daqiqa o'tmadi

        env.clock.advance(minutes=1)
        env.bankuz.answers["nbu"] = usd()                            # sayt tiklandi
        report = await env.service.refresh_due()
        assert report.updated == ("nbu",)                            # faqat xato bergan bank
        assert env.bankuz.calls[-1] == ["nbu"]

    run(tmp_path, answers, scenario)


def test_provider_exception_only_affects_its_banks(tmp_path: Path) -> None:
    async def scenario(env: Env) -> None:
        env.bankuz.answers = {"nbu": RuntimeError("bug"), "hamkorbank": usd()}
        report = await env.service.refresh_due()
        assert report.failed == ("nbu", "hamkorbank")
        assert report.updated == ("poytaxt",)

    run(tmp_path, ALL_OK, scenario)


def test_site_down_keeps_last_saved_rates(tmp_path: Path) -> None:
    async def scenario(env: Env) -> None:
        await env.service.refresh_due()
        env.clock.advance(minutes=30)
        env.bankuz.answers = {"nbu": "saytga ulanib bo'lmadi", "hamkorbank": "saytga ulanib bo'lmadi"}
        report = await env.service.refresh_due()
        assert report.failed == ("nbu", "hamkorbank")

        board = await env.service.get("USD")
        assert [(q.bank_code, q.rate.buy) for q in board.quotes] == [
            ("poytaxt", Decimal("12120")), ("nbu", Decimal("12150")), ("hamkorbank", Decimal("12130"))]

    run(tmp_path, ALL_OK, scenario)


# ---------- mantiqiy tekshiruv ----------

def test_insane_rate_is_not_saved_but_others_are(tmp_path: Path, caplog) -> None:
    answers = {**ALL_OK, "nbu": (rate("USD", "1215", "12240"), rate("EUR", "13040", "13250"))}

    async def scenario(env: Env) -> None:
        report = await env.service.refresh_due()
        assert "nbu" in report.updated                              # EUR saqlandi
        assert [q.bank_code for q in (await env.service.get("USD")).quotes] == ["poytaxt", "hamkorbank"]
        assert [q.bank_code for q in (await env.service.get("EUR")).quotes] == ["nbu"]

    run(tmp_path, answers, scenario)
    assert "NBU: kurs rad etildi: USD" in caplog.text


def test_bank_with_only_insane_rates_counts_as_failed(tmp_path: Path) -> None:
    answers = {**ALL_OK, "poytaxt": usd("12240", "12120")}           # ustunlar almashgan

    async def scenario(env: Env) -> None:
        report = await env.service.refresh_due()
        assert report.failed == ("poytaxt",)

    run(tmp_path, answers, scenario)


def test_without_cbu_only_basic_checks_apply(tmp_path: Path, caplog) -> None:
    """CBU olinmasa: CBU'dan uzoq kurs (lekin 1–3-shartlardan o'tadi) saqlanadi."""
    answers = {**ALL_OK, "nbu": usd("1215", "1224")}

    async def scenario(env: Env) -> None:
        report = await env.service.refresh_due()
        assert report.updated == ("nbu", "hamkorbank", "poytaxt")

    run(tmp_path, answers, scenario, cbu=CbuApiError("cbu.uz ishlamayapti"))
    assert "CBU kursi olinmadi" in caplog.text


def test_with_cbu_far_rate_is_rejected(tmp_path: Path) -> None:
    answers = {**ALL_OK, "nbu": usd("1215", "1224")}

    async def scenario(env: Env) -> None:
        report = await env.service.refresh_due()
        assert report.failed == ("nbu",)

    run(tmp_path, answers, scenario)


# ---------- o'qish: eskirganlik va eng yaxshi kurs ----------

def test_get_does_not_touch_providers(tmp_path: Path) -> None:
    async def scenario(env: Env) -> None:
        board = await env.service.get("USD")
        assert board.quotes == () and board.cheapest_to_buy == () and board.best_to_sell == ()
        assert env.calls == [] and env.cbu_calls == 0
        assert board.checked_at == START

    run(tmp_path, ALL_OK, scenario)


def test_freshness_stale_shown_expired_hidden(tmp_path: Path) -> None:
    tashkent_now = START.astimezone(TASHKENT)
    answers = {
        "nbu": usd(updated_at=tashkent_now - timedelta(hours=1)),
        "hamkorbank": usd(updated_at=tashkent_now - timedelta(hours=30)),
        "poytaxt": usd(updated_at=tashkent_now - timedelta(days=4)),
    }

    async def scenario(env: Env) -> None:
        await env.service.refresh_due()
        board = await env.service.get("USD")
        assert [(q.bank_code, q.freshness) for q in board.quotes] == [
            ("nbu", Freshness.FRESH), ("hamkorbank", Freshness.STALE)]   # Poytaxt yashirildi

    run(tmp_path, answers, scenario)


def test_rates_become_stale_as_time_passes(tmp_path: Path) -> None:
    async def scenario(env: Env) -> None:
        await env.service.refresh_due()
        env.clock.advance(hours=25)
        assert {q.freshness for q in (await env.service.get("USD")).quotes} == {Freshness.STALE}
        env.clock.advance(days=3)
        assert (await env.service.get("USD")).quotes == ()

    run(tmp_path, ALL_OK, scenario)


def test_best_rates_with_tie_and_stale_excluded(tmp_path: Path) -> None:
    """11.1 dagi namuna: Poytaxt eskirgan (sotish 12 230 eng arzon bo'lsa ham hisobga olinmaydi)."""
    stale = START.astimezone(TASHKENT) - timedelta(hours=29, minutes=30)
    answers = {
        "nbu": usd("12150", "12240"),
        "hamkorbank": usd("12130", "12240"),
        "poytaxt": usd("12120", "12230", updated_at=stale),
    }

    async def scenario(env: Env) -> None:
        await env.service.refresh_due()
        board = await env.service.get("USD")
        # olish uchun eng arzon (bank sotish kursi eng kichik): NBU va Hamkorbank teng
        assert [q.bank_code for q in board.cheapest_to_buy] == ["nbu", "hamkorbank"]
        # sotish uchun eng qimmat (bank sotib olish kursi eng katta): NBU
        assert [q.bank_code for q in board.best_to_sell] == ["nbu"]

    run(tmp_path, answers, scenario)


def test_no_best_rates_when_all_are_stale(tmp_path: Path) -> None:
    async def scenario(env: Env) -> None:
        await env.service.refresh_due()
        env.clock.advance(hours=30)
        board = await env.service.get("USD")
        assert len(board.quotes) == 3
        assert board.cheapest_to_buy == () and board.best_to_sell == ()

    run(tmp_path, ALL_OK, scenario)


# ---------- 11.7: foydalanuvchi nuqtai nazari, tartib, "tayyor" belgisi ----------

def test_customer_prices_swap_bank_buy_and_sell() -> None:
    """Olish = bankning SOTISH kursi, Sotish = bankning SOTIB OLISH kursi."""
    prices = customer_prices(rate("USD", buy="12150", sell="12240"))
    assert prices.to_buy == Decimal("12240")
    assert prices.to_sell == Decimal("12150")


def test_order_fresh_by_buy_price_then_stale_at_bottom(tmp_path: Path) -> None:
    now = START.astimezone(TASHKENT)
    stale = now - timedelta(hours=30)
    banks = [
        BankSource("a", "A", BANKUZ, "u"),
        BankSource("b", "B", BANKUZ, "u"),
        BankSource("c", "C", BANKUZ, "u"),
        BankSource("d", "D", BANKUZ, "u"),
        BankSource("e", "E", BANKUZ, "u"),
    ]
    answers = {
        "a": usd("12100", "12200", updated_at=stale),   # eng arzon, lekin eskirgan
        "b": usd("12150", "12260"),
        "c": usd("12160", "12240"),
        "d": usd("12130", "12240"),                     # c bilan teng: sources.py tartibi
        "e": usd("12000", "12300", updated_at=stale),
    }

    async def scenario(env: Env) -> None:
        env.service._banks = banks
        await env.service.prepare()
        await env.service.refresh_due()
        board = await env.service.get("USD")
        assert [q.bank_code for q in board.quotes] == ["c", "d", "b", "a", "e"]
        assert [q.bank_code for q in board.cheapest_to_buy] == ["c", "d"]   # eskirgan "a" emas
        assert [q.bank_code for q in board.best_to_sell] == ["c"]           # eskirgan emas

    run(tmp_path, answers, scenario)


def test_ready_only_after_first_refresh_finishes(tmp_path: Path) -> None:
    async def scenario(env: Env) -> None:
        assert not (await env.service.get("USD")).ready
        await env.service.refresh_due()
        assert (await env.service.get("USD")).ready

    run(tmp_path, ALL_OK, scenario)


def test_ready_even_if_first_refresh_fails(tmp_path: Path) -> None:
    """Saytlar ishlamasa ham "yuklanmoqda" abadiy qolmaydi: "olib bo'lmadi" chiqadi."""
    async def scenario(env: Env) -> None:
        env.service._cbu_rates = _broken_cbu
        with pytest.raises(RuntimeError):
            await env.service.refresh_due()
        board = await env.service.get("USD")
        assert board.ready and board.quotes == ()

    run(tmp_path, ALL_OK, scenario)


async def _broken_cbu() -> dict[str, Decimal]:
    raise RuntimeError("kutilmagan xato")


# ---------- fon vazifasi bilan birga ----------

def test_works_as_background_job(tmp_path: Path) -> None:
    """run_periodically + refresh_due: birinchi yangilash darhol, bot to'xtaganda toza to'xtaydi."""
    from bot.services.scheduler import start_periodic, stop_task

    async def scenario(env: Env) -> None:
        task = start_periodic("bank_rates", env.service.refresh_due, interval=3600)
        for _ in range(100):                       # birinchi yangilash tugashini kutamiz
            if len((await env.service.get("USD")).quotes) == 3:
                break
            await asyncio.sleep(0.01)
        await stop_task(task)
        assert task.cancelled()
        assert len((await env.service.get("USD")).quotes) == 3

    run(tmp_path, ALL_OK, scenario)


@pytest.mark.parametrize("currency", ["USD", "EUR", "RUB"])
def test_currencies_are_separate(tmp_path: Path, currency: str) -> None:
    answers = {code: (rate("USD", "12150", "12240"), rate("EUR", "13040", "13250"),
                      rate("RUB", "120", "155")) for code in ("nbu", "hamkorbank", "poytaxt")}

    async def scenario(env: Env) -> None:
        await env.service.refresh_due()
        board = await env.service.get(currency)
        assert board.currency == currency
        assert {q.rate.currency for q in board.quotes} == {currency}

    run(tmp_path, answers, scenario)
