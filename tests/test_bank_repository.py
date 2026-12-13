"""bot/db/banks.py uchun testlar. Har bir test vaqtinchalik papkadagi haqiqiy SQLite fayli bilan."""

import asyncio
from collections.abc import Awaitable, Callable
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

import pytest

from bot.db.banks import BankRepository
from bot.db.database import Database
from bot.services.banks.base import BANKUZ, OPEN_DATA, TASHKENT, BankRate, BankSource

NBU = BankSource("nbu", "NBU", BANKUZ, "https://bank.uz/currency/bank/nbu")
HAMKOR = BankSource("hamkorbank", "Hamkorbank", BANKUZ, "https://bank.uz/currency/bank/hamkorbank")
POYTAXT = BankSource("poytaxt", "Poytaxt bank", OPEN_DATA, "https://poytaxtbank.uz/json/")
BANKS = [NBU, HAMKOR, POYTAXT]

UPDATED = datetime(2026, 12, 13, 14, 31, tzinfo=TASHKENT)
FETCHED = datetime(2026, 12, 13, 9, 45, tzinfo=timezone.utc)


def rate(currency: str, buy: str, sell: str, updated_at: datetime = UPDATED) -> BankRate:
    return BankRate(currency, Decimal(buy), Decimal(sell), updated_at)


def run(tmp_path: Path, scenario: Callable[[BankRepository, Database], Awaitable[None]]) -> None:
    """Baza ochiladi, banklar sozlamaga moslanadi, scenario bajariladi, baza yopiladi."""
    async def main() -> None:
        db = await Database.connect(tmp_path / "k.db")
        try:
            repo = BankRepository(db)
            await repo.sync_banks(BANKS)
            await scenario(repo, db)
        finally:
            await db.close()
    asyncio.run(main())


async def count(db: Database, table: str) -> int:
    async with db.connection.execute(f"SELECT COUNT(*) FROM {table}") as cursor:
        return (await cursor.fetchone())[0]


# ---------- saqlash va o'qish ----------

def test_empty_database_has_no_rates(tmp_path: Path) -> None:
    async def scenario(repo: BankRepository, db: Database) -> None:
        assert await repo.latest("USD") == []
        assert await repo.last_fetched() == {}
        assert await count(db, "banks") == 3

    run(tmp_path, scenario)


def test_save_and_read_back_exactly(tmp_path: Path) -> None:
    async def scenario(repo: BankRepository, db: Database) -> None:
        await repo.save_rates("nbu", (rate("USD", "12150", "12240"), rate("RUB", "120.5", "155.25")), FETCHED)

        (usd,) = await repo.latest("USD")
        assert (usd.bank_code, usd.bank_name) == ("nbu", "NBU")
        assert usd.rate == rate("USD", "12150", "12240")
        assert usd.fetched_at == FETCHED

        (rub,) = await repo.latest("RUB")
        assert (rub.rate.buy, rub.rate.sell) == (Decimal("120.5"), Decimal("155.25"))
        assert await repo.latest("EUR") == []

    run(tmp_path, scenario)


def test_decimal_is_stored_as_exact_text(tmp_path: Path) -> None:
    """REAL bo'lganda 0.1 + 0.2 kabi sonlar buzilardi; TEXT aniq saqlaydi."""
    async def scenario(repo: BankRepository, db: Database) -> None:
        await repo.save_rates("nbu", (rate("USD", "12150.10", "12240.20"),), FETCHED)
        async with db.connection.execute("SELECT buy, sell, typeof(buy) FROM bank_rates") as cursor:
            assert await cursor.fetchone() == ("12150.10", "12240.20", "text")
        (usd,) = await repo.latest("USD")
        assert str(usd.rate.buy) == "12150.10"

    run(tmp_path, scenario)


def test_times_keep_their_time_zones(tmp_path: Path) -> None:
    """Bankning vaqti +05:00 bilan, biz olgan vaqt UTC'da saqlanadi."""
    async def scenario(repo: BankRepository, db: Database) -> None:
        fetched_tashkent = datetime(2026, 12, 13, 14, 45, 30, 123456, tzinfo=TASHKENT)
        await repo.save_rates("nbu", (rate("USD", "12150", "12240"),), fetched_tashkent)

        async with db.connection.execute("SELECT bank_updated_at, fetched_at FROM bank_rates") as cursor:
            assert await cursor.fetchone() == ("2026-12-13T14:31:00+05:00", "2026-12-13T09:45:30+00:00")

        (usd,) = await repo.latest("USD")
        assert usd.rate.updated_at.utcoffset() == timedelta(hours=5)
        assert usd.fetched_at == datetime(2026, 12, 13, 9, 45, 30, tzinfo=timezone.utc)

    run(tmp_path, scenario)


# ---------- upsert ----------

def test_second_save_replaces_first(tmp_path: Path) -> None:
    async def scenario(repo: BankRepository, db: Database) -> None:
        await repo.save_rates("nbu", (rate("USD", "12150", "12240"),), FETCHED)
        later = FETCHED + timedelta(minutes=30)
        newer = rate("USD", "12160", "12250", UPDATED + timedelta(minutes=30))
        await repo.save_rates("nbu", (newer,), later)

        (usd,) = await repo.latest("USD")
        assert usd.rate == newer and usd.fetched_at == later
        assert await count(db, "bank_rates") == 1    # ikkinchi qator qo'shilmadi

    run(tmp_path, scenario)


def test_missing_currency_keeps_old_rate(tmp_path: Path) -> None:
    """Yangi javobda EUR bo'lmasa, EUR ning eski kursi o'chirilmaydi."""
    async def scenario(repo: BankRepository, db: Database) -> None:
        await repo.save_rates("nbu", (rate("USD", "12150", "12240"), rate("EUR", "13040", "13250")), FETCHED)
        await repo.save_rates("nbu", (rate("USD", "12160", "12250"),), FETCHED + timedelta(minutes=30))

        (eur,) = await repo.latest("EUR")
        assert eur.rate.buy == Decimal("13040") and eur.fetched_at == FETCHED

    run(tmp_path, scenario)


def test_banks_are_separate(tmp_path: Path) -> None:
    async def scenario(repo: BankRepository, db: Database) -> None:
        await repo.save_rates("nbu", (rate("USD", "12150", "12240"),), FETCHED)
        await repo.save_rates("hamkorbank", (rate("USD", "12130", "12240"),), FETCHED)
        assert [r.rate.buy for r in await repo.latest("USD")] == [Decimal("12150"), Decimal("12130")]

    run(tmp_path, scenario)


# ---------- tartib va sozlama ----------

def test_latest_follows_sources_order(tmp_path: Path) -> None:
    async def scenario(repo: BankRepository, db: Database) -> None:
        for code in ("poytaxt", "hamkorbank", "nbu"):        # teskari tartibda saqlanadi
            await repo.save_rates(code, (rate("USD", "12150", "12240"),), FETCHED)
        assert [r.bank_code for r in await repo.latest("USD")] == ["nbu", "hamkorbank", "poytaxt"]

        await repo.sync_banks([POYTAXT, NBU, HAMKOR])         # sozlamada tartib o'zgardi
        assert [r.bank_code for r in await repo.latest("USD")] == ["poytaxt", "nbu", "hamkorbank"]

    run(tmp_path, scenario)


def test_removed_bank_is_hidden_but_rates_are_kept(tmp_path: Path) -> None:
    async def scenario(repo: BankRepository, db: Database) -> None:
        await repo.save_rates("hamkorbank", (rate("USD", "12130", "12240"),), FETCHED)
        await repo.sync_banks([NBU, POYTAXT])                 # Hamkorbank olib tashlandi
        assert await repo.latest("USD") == []
        assert await count(db, "bank_rates") == 1

        await repo.sync_banks(BANKS)                          # qaytarildi: kursi yana ko'rinadi
        assert [r.bank_code for r in await repo.latest("USD")] == ["hamkorbank"]

    run(tmp_path, scenario)


def test_sync_updates_name_and_does_not_duplicate(tmp_path: Path) -> None:
    async def scenario(repo: BankRepository, db: Database) -> None:
        await repo.save_rates("nbu", (rate("USD", "12150", "12240"),), FETCHED)
        renamed = BankSource("nbu", "O'zmilliybank", BANKUZ, NBU.url)
        await repo.sync_banks([renamed, HAMKOR, POYTAXT])
        await repo.sync_banks([renamed, HAMKOR, POYTAXT])     # ikki marta: takrorlanmaydi

        assert await count(db, "banks") == 3
        (usd,) = await repo.latest("USD")
        assert usd.bank_name == "O'zmilliybank"

    run(tmp_path, scenario)


# ---------- oxirgi olingan vaqt ----------

def test_last_fetched_per_bank(tmp_path: Path) -> None:
    async def scenario(repo: BankRepository, db: Database) -> None:
        later = FETCHED + timedelta(minutes=30)
        await repo.save_rates("nbu", (rate("USD", "12150", "12240"), rate("EUR", "13040", "13250")), FETCHED)
        await repo.save_rates("nbu", (rate("USD", "12160", "12250"),), later)   # EUR eski qoldi
        await repo.save_rates("poytaxt", (rate("USD", "12120", "12230"),), FETCHED)

        assert await repo.last_fetched() == {"nbu": later, "poytaxt": FETCHED}  # Hamkorbank yo'q

    run(tmp_path, scenario)


# ---------- xatolar ----------

def test_unknown_bank_is_rejected(tmp_path: Path) -> None:
    async def scenario(repo: BankRepository, db: Database) -> None:
        with pytest.raises(ValueError, match="Noma'lum bank"):
            await repo.save_rates("ipoteka", (rate("USD", "12090", "12225"),), FETCHED)

    run(tmp_path, scenario)


@pytest.mark.parametrize("which", ["fetched_at", "updated_at"])
def test_naive_datetime_is_rejected(tmp_path: Path, which: str) -> None:
    naive = datetime(2026, 12, 13, 14, 31)

    async def scenario(repo: BankRepository, db: Database) -> None:
        if which == "fetched_at":
            args = ((rate("USD", "1", "2"),), naive)
        else:
            args = ((rate("USD", "1", "2", naive),), FETCHED)
        with pytest.raises(ValueError, match=which):
            await repo.save_rates("nbu", *args)
        assert await count(db, "bank_rates") == 0

    run(tmp_path, scenario)


def test_rates_survive_bot_restart(tmp_path: Path) -> None:
    """Sayt ishlamasa, bot qayta ishga tushganda ham oxirgi saqlangan kurs bor."""
    path = tmp_path / "kursbot.db"

    async def first_run() -> None:
        db = await Database.connect(path)
        repo = BankRepository(db)
        await repo.sync_banks(BANKS)
        await repo.save_rates("nbu", (rate("USD", "12150", "12240"),), FETCHED)
        await db.close()

    async def second_run() -> None:
        db = await Database.connect(path)
        try:
            repo = BankRepository(db)
            await repo.sync_banks(BANKS)
            (usd,) = await repo.latest("USD")
            assert usd.rate.buy == Decimal("12150")
        finally:
            await db.close()

    asyncio.run(first_run())
    asyncio.run(second_run())
