"""SQLite bazasiga ulanish va migratsiyalar.

Migratsiya: bazaning tuzilmasini o'zgartiruvchi raqamlangan SQL qadami.
Baza qaysi qadamgacha yangilanganini `PRAGMA user_version` da saqlaydi;
ulanishda faqat bajarilmagan qadamlar bajariladi, eski ma'lumot saqlanib qoladi.

Yangi jadval kerak bo'lsa: MIGRATIONS oxiriga YANGI element qo'shing.
Eski elementlarni hech qachon o'zgartirmang: ular allaqachon bajarilgan bazalar bor.
"""

import logging
from pathlib import Path

import aiosqlite

logger = logging.getLogger(__name__)

MIGRATIONS: list[str] = [
    # 1 (v1.1): foydalanuvchilar va ularning tili
    """
    CREATE TABLE users (
        id          INTEGER PRIMARY KEY,               -- Telegram foydalanuvchi ID
        language    TEXT    NOT NULL,                  -- uz_latn | uz_cyrl | ru | en
        created_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """,
    # Kelajakda (namuna):
    # 2: alerts(id, user_id REFERENCES users(id), currency, direction, threshold TEXT, ...)
    # 3: banks(id, code, name) va bank_rates(bank_id, currency, buy TEXT, sell TEXT, ...)
]


class DatabaseError(Exception):
    """Baza bilan ishlashda xato."""


class Database:
    """Bitta SQLite ulanishi. Yaratish: `db = await Database.connect(path)`."""

    def __init__(self, connection: aiosqlite.Connection) -> None:
        self.connection = connection

    @classmethod
    async def connect(cls, path: Path | str) -> "Database":
        """Bazani ochadi (fayl yo'q bo'lsa, yaratadi) va migratsiyalarni bajaradi."""
        if str(path) != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)

        connection = await aiosqlite.connect(path)
        # SQLite'da jadvallar orasidagi bog'lanish tekshiruvi odatda o'chiq
        await connection.execute("PRAGMA foreign_keys = ON")

        db = cls(connection)
        try:
            await db.migrate()
        except BaseException:
            await connection.close()
            raise
        return db

    async def version(self) -> int:
        """Baza qaysi migratsiyagacha yangilangan."""
        async with self.connection.execute("PRAGMA user_version") as cursor:
            row = await cursor.fetchone()
        return row[0]

    async def migrate(self) -> None:
        """Bajarilmagan migratsiyalarni tartib bilan bajaradi."""
        current = await self.version()
        latest = len(MIGRATIONS)

        if current > latest:
            raise DatabaseError(
                f"Baza versiyasi ({current}) koddagidan ({latest}) yangi. "
                "Botning yangiroq versiyasini ishga tushiring."
            )

        for number in range(current + 1, latest + 1):
            sql = MIGRATIONS[number - 1]
            # Qadam va versiya raqami bitta tranzaksiyada: yarim bajarilib qolmaydi
            script = f"BEGIN;\n{sql}\nPRAGMA user_version = {number};\nCOMMIT;"
            try:
                await self.connection.executescript(script)
            except Exception as error:
                await self.connection.rollback()
                raise DatabaseError(f"{number}-migratsiya bajarilmadi: {error}") from error
            logger.info("Baza %d-migratsiyagacha yangilandi", number)

    async def close(self) -> None:
        await self.connection.close()
