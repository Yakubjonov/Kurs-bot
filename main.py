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

from bot.config import ConfigError, load_config
from bot.handlers import get_routers

logger = logging.getLogger(__name__)

# Telegram'dagi "Menu" tugmasida ko'rinadigan buyruqlar
BOT_COMMANDS = [
    BotCommand(command="start", description="Botni ishga tushirish"),
    BotCommand(command="help", description="Yordam"),
]


async def main() -> None:
    config = load_config()

    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()
    dp.include_routers(*get_routers())

    logger.info("Bot ishga tushmoqda...")
    await bot.set_my_commands(BOT_COMMANDS)
    await dp.start_polling(bot)


def run() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    )

    try:
        asyncio.run(main())
    except ConfigError as error:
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
