"""Botsiz sinash: hamma banklarni haqiqiy saytlardan olib, natijani ko'rsatadi.

    python -m bot.services.banks

Xotiradagi vaqtinchalik baza ishlatiladi: data/ dagi haqiqiy bazaga tegilmaydi.
"""

import asyncio
import logging

from bot.db.banks import BankRepository
from bot.db.database import Database
from bot.services.banks.base import CURRENCIES, TASHKENT, Freshness
from bot.services.banks.service import BankRatesService


async def main() -> None:
    db = await Database.connect(":memory:")
    try:
        service = BankRatesService(BankRepository(db))
        await service.prepare()
        report = await service.refresh_due()
        print(f"\nYangilandi: {', '.join(report.updated) or '-'};  xato: {', '.join(report.failed) or '-'}\n")

        for currency in CURRENCIES:
            board = await service.get(currency)
            print(f"{currency} (foydalanuvchi uchun: olish / sotish)")
            for quote in board.quotes:
                stale = " ⚠️" if quote.freshness is Freshness.STALE else ""
                when = quote.rate.updated_at.astimezone(TASHKENT)
                print(f"  {quote.bank_name:<14} {quote.prices.to_buy:>8} / {quote.prices.to_sell:<8}"
                      f" {when:%d.%m.%Y %H:%M}{stale}")
            print(f"  olish uchun eng arzon:   {', '.join(q.bank_name for q in board.cheapest_to_buy) or '-'}")
            print(f"  sotish uchun eng qimmat: {', '.join(q.bank_name for q in board.best_to_sell) or '-'}\n")
    finally:
        await db.close()


logging.basicConfig(level=logging.INFO, format="%(levelname)-7s | %(name)s | %(message)s")
asyncio.run(main())
