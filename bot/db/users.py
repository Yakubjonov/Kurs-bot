"""Foydalanuvchilar jadvali: tilni o'qish va saqlash."""

from bot.db.database import Database
from bot.i18n import LANGUAGES


class UserRepository:
    """`users` jadvali bilan ishlash. SQL faqat shu yerda."""

    def __init__(self, db: Database) -> None:
        self._db = db

    async def get_language(self, user_id: int) -> str | None:
        """Foydalanuvchi tanlagan til yoki None (hali tanlamagan)."""
        async with self._db.connection.execute(
            "SELECT language FROM users WHERE id = ?", (user_id,)
        ) as cursor:
            row = await cursor.fetchone()
        return row[0] if row else None

    async def set_language(self, user_id: int, language: str) -> None:
        """Tilni saqlaydi: yangi foydalanuvchini qo'shadi yoki mavjudini yangilaydi."""
        if language not in LANGUAGES:
            raise ValueError(f"Noma'lum til: {language!r}")

        await self._db.connection.execute(
            """
            INSERT INTO users (id, language) VALUES (?, ?)
            ON CONFLICT (id) DO UPDATE SET
                language = excluded.language,
                updated_at = CURRENT_TIMESTAMP
            """,
            (user_id, language),
        )
        await self._db.connection.commit()
