"""bot/db/ uchun testlar. Har bir test vaqtinchalik papkadagi haqiqiy SQLite fayli bilan."""

import asyncio
from pathlib import Path

import pytest

from bot.db import database
from bot.db.database import Database, DatabaseError
from bot.db.users import UserRepository

USER = 123456789


async def _tables(db: Database) -> set[str]:
    async with db.connection.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table'"
    ) as cursor:
        return {row[0] for row in await cursor.fetchall()}


# --- Ulanish va migratsiyalar ------------------------------------------------

def test_creates_folder_file_and_schema(tmp_path: Path) -> None:
    path = tmp_path / "data" / "kursbot.db"

    async def scenario() -> None:
        db = await Database.connect(path)
        try:
            assert await db.version() == len(database.MIGRATIONS) == 1
            assert "users" in await _tables(db)
        finally:
            await db.close()

    asyncio.run(scenario())
    assert path.is_file()


def test_foreign_keys_are_enabled(tmp_path: Path) -> None:
    async def scenario() -> None:
        db = await Database.connect(tmp_path / "k.db")
        try:
            async with db.connection.execute("PRAGMA foreign_keys") as cursor:
                assert (await cursor.fetchone())[0] == 1
        finally:
            await db.close()

    asyncio.run(scenario())


def test_failed_migration_leaves_no_half_changes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Xato bergan migratsiya to'liq bekor qilinadi, versiya oshmaydi."""
    broken = database.MIGRATIONS + [
        "CREATE TABLE half_done (id INTEGER); THIS IS NOT SQL;"
    ]
    monkeypatch.setattr(database, "MIGRATIONS", broken)

    async def scenario() -> None:
        with pytest.raises(DatabaseError, match="2-migratsiya"):
            await Database.connect(tmp_path / "k.db")

        monkeypatch.setattr(database, "MIGRATIONS", broken[:1])
        db = await Database.connect(tmp_path / "k.db")
        try:
            assert await db.version() == 1
            assert "half_done" not in await _tables(db)
        finally:
            await db.close()

    asyncio.run(scenario())


def test_refuses_database_from_newer_bot(tmp_path: Path) -> None:
    async def scenario() -> None:
        db = await Database.connect(tmp_path / "k.db")
        await db.connection.execute("PRAGMA user_version = 99")
        await db.close()

        with pytest.raises(DatabaseError, match="yangi"):
            await Database.connect(tmp_path / "k.db")

    asyncio.run(scenario())


# --- Til saqlash -------------------------------------------------------------

def test_unknown_user_has_no_language(tmp_path: Path) -> None:
    async def scenario() -> None:
        db = await Database.connect(tmp_path / "k.db")
        try:
            assert await UserRepository(db).get_language(USER) is None
        finally:
            await db.close()

    asyncio.run(scenario())


def test_set_and_change_language(tmp_path: Path) -> None:
    async def scenario() -> None:
        db = await Database.connect(tmp_path / "k.db")
        users = UserRepository(db)
        try:
            await users.set_language(USER, "ru")
            assert await users.get_language(USER) == "ru"

            await users.set_language(USER, "uz_cyrl")
            assert await users.get_language(USER) == "uz_cyrl"

            async with db.connection.execute("SELECT COUNT(*) FROM users") as cursor:
                assert (await cursor.fetchone())[0] == 1  # ikkinchi qator qo'shilmadi
        finally:
            await db.close()

    asyncio.run(scenario())


def test_languages_of_different_users_are_separate(tmp_path: Path) -> None:
    async def scenario() -> None:
        db = await Database.connect(tmp_path / "k.db")
        users = UserRepository(db)
        try:
            await users.set_language(1, "en")
            await users.set_language(2, "uz_latn")
            assert await users.get_language(1) == "en"
            assert await users.get_language(2) == "uz_latn"
        finally:
            await db.close()

    asyncio.run(scenario())


def test_unknown_language_is_rejected(tmp_path: Path) -> None:
    async def scenario() -> None:
        db = await Database.connect(tmp_path / "k.db")
        try:
            with pytest.raises(ValueError):
                await UserRepository(db).set_language(USER, "de")
        finally:
            await db.close()

    asyncio.run(scenario())


def test_language_survives_bot_restart(tmp_path: Path) -> None:
    """Baza yopilib qayta ochilganda (bot qayta ishga tushganda) til saqlanib qoladi."""
    path = tmp_path / "kursbot.db"

    async def first_run() -> None:
        db = await Database.connect(path)
        await UserRepository(db).set_language(USER, "en")
        await db.close()

    async def second_run() -> None:
        db = await Database.connect(path)  # migratsiya qayta ishlaydi, lekin hech narsa qilmaydi
        try:
            assert await db.version() == 1
            assert await UserRepository(db).get_language(USER) == "en"
        finally:
            await db.close()

    asyncio.run(first_run())
    asyncio.run(second_run())
