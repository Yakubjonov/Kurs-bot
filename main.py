"""Botni ishga tushiruvchi asosiy fayl.

Ishga tushirish:  python main.py
To'xtatish:       Ctrl+C
"""

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramUnauthorizedError
from aiogram.types import BotCommand
from aiogram.utils.token import TokenValidationError

from bot.config import BASE_DIR, ConfigError, load_config
from bot.db.database import Database, DatabaseError
from bot.db.users import UserRepository
from bot.handlers import get_routers
from bot.handlers.errors import on_error
from bot.i18n import DEFAULT_LANGUAGE, t
from bot.middlewares.language import LanguageMiddleware
from bot.utils.unrecognized import setup_unrecognized_log

logger = logging.getLogger(__name__)

# Telegram ilovasi tili -> bizning til. Telegram lotin/kirill o'zbekchani ajratmaydi.
TELEGRAM_LANGUAGE_CODES = {"uz": "uz_latn", "ru": "ru", "en": "en"}


def bot_commands(lang: str) -> list[BotCommand]:
    """Telegram'dagi "Menu" tugmasida ko'rinadigan buyruqlar (tanlangan tilda).

    /til va /language ikkalasi ham har doim ishlaydi; menyuda tilga mosi ko'rinadi.
    """
    language_command = "til" if lang.startswith("uz") else "language"
    return [
        BotCommand(command="start", description=t(lang, "commands.start")),
        BotCommand(command="help", description=t(lang, "commands.help")),
        BotCommand(command=language_command, description=t(lang, "commands.language")),
    ]


async def set_commands(bot: Bot) -> None:
    # Ilova tili ro'yxatda bo'lmasa, Telegram shu (language_code'siz) ro'yxatni ko'rsatadi
    await bot.set_my_commands(bot_commands(DEFAULT_LANGUAGE))
    for telegram_code, lang in TELEGRAM_LANGUAGE_CODES.items():
        await bot.set_my_commands(bot_commands(lang), language_code=telegram_code)


def create_dispatcher(users: UserRepository) -> Dispatcher:
    """Router'lar, til middleware'i va xato ushlagich ulangan Dispatcher."""
    dp = Dispatcher()
    language = LanguageMiddleware(users)
    # outer: filtrlardan OLDIN ishlaydi, shuning uchun filtrlar ham `lang` ni ko'radi
    dp.message.outer_middleware(language)
    dp.callback_query.outer_middleware(language)
    dp.include_routers(*get_routers())
    dp.errors.register(on_error)  # barcha router'lardagi kutilmagan xatolar
    return dp


async def main() -> None:
    config = load_config()

    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    db = await Database.connect(config.db_path)
    try:
        dp = create_dispatcher(UserRepository(db))
        logger.info("Bot ishga tushmoqda... (baza: %s)", config.db_path)
        await set_commands(bot)
        await dp.start_polling(bot)
    finally:
        await db.close()
        await bot.session.close()


def run() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    )
    setup_unrecognized_log(BASE_DIR / "logs" / "unrecognized.log")

    try:
        asyncio.run(main())
    except (ConfigError, DatabaseError) as error:
        logger.error("%s", error)
        sys.exit(1)
    except (TokenValidationError, TelegramUnauthorizedError):
        logger.error(
            "Token noto'g'ri. .env faylidagi BOT_TOKEN ni @BotFather bergan "
            "token bilan solishtiring (bo'sh joy va qo'shtirnoqsiz)."
        )
        sys.exit(1)
    except KeyboardInterrupt:
        logger.info("Bot to'xtatildi.")


if __name__ == "__main__":
    run()
