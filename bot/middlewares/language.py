"""Foydalanuvchi tilini aniqlab, handler'larga beruvchi middleware.

Handler'lar quyidagilarni parametr sifatida so'rashi mumkin (aiogram o'zi beradi):
    lang         - "uz_latn" | "uz_cyrl" | "ru" | "en"
    lang_chosen  - foydalanuvchi tilni o'zi tanlaganmi (False: taxmin qilingan)
    users        - UserRepository (tilni saqlash uchun)
"""

from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User

from bot.db.users import UserRepository
from bot.i18n import DEFAULT_LANGUAGE, guess_language

Handler = Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]]


class LanguageMiddleware(BaseMiddleware):
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    async def __call__(
        self, handler: Handler, event: TelegramObject, data: dict[str, Any]
    ) -> Any:
        # aiogram o'zi qo'yadi (o'zining middleware'i bizdan oldin ishlaydi)
        user: User | None = data.get("event_from_user")
        saved = await self.users.get_language(user.id) if user else None

        if saved is not None:
            data["lang"] = saved
        elif user is not None:
            # Hali tanlamagan: Telegram ilovasi tilidan taxmin
            data["lang"] = guess_language(user.language_code)
        else:
            data["lang"] = DEFAULT_LANGUAGE

        data["lang_chosen"] = saved is not None
        data["users"] = self.users
        return await handler(event, data)
