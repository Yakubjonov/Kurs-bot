"""Foydalanuvchilar jadvali: tilni o'qish va saqlash."""

from bot.db.database import Database
from bot.i18n import LANGUAGES

_NOT_LOADED = object()  # kesh uchun belgi: "hali bazadan o'qilmagan"


class UserRepository:
    """`users` jadvali bilan ishlash. SQL faqat shu yerda.

    Til xotirada keshlanadi: middleware uni har bir xabarda so'raydi,
    bazadan esa har foydalanuvchi uchun faqat bir marta o'qiladi.
    """

    def __init__(self, db: Database) -> None:
        self._db = db
        self._languages: dict[int, str | None] = {}

    async def get_language(self, user_id: int) -> str | None:
        """Foydalanuvchi tanlagan til yoki None (hali tanlamagan)."""
        cached = self._languages.get(user_id, _NOT_LOADED)
        if cached is not _NOT_LOADED:
            return cached

        async with self._db.connection.execute(
            "SELECT language FROM users WHERE id = ?", (user_id,)
        ) as cursor:
            row = await cursor.fetchone()
        language = row[0] if row else None
        self._languages[user_id] = language
        return language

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
        self._languages[user_id] = language  # bazaga yozilgandan KEYIN
