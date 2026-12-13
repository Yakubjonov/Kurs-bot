"""Bank kurslari jadvallari (`banks`, `bank_rates`): saqlash va o'qish. SQL faqat shu yerda.

Har bir bank va valyuta uchun faqat OXIRGI kurs saqlanadi (upsert). Yangi kurs kelmasa,
eskisi o'chirilmaydi: sayt ishlamay qolsa, bot oxirgi saqlangan kursni ko'rsataveradi.

Summalar TEXT: Decimal <-> matn aniq ishlaydi (REAL kasr sonlar yaxlitlash xatosi beradi).
Vaqtlar ISO matn: bankning o'z vaqti (+05:00 bilan) va biz olgan vaqt (UTC).
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal

from bot.db.database import Database
from bot.services.banks.base import BankRate, BankSource


@dataclass(frozen=True)
class StoredRate:
    """Bazadagi bitta kurs: qaysi bank, kurs va biz uni qachon olganmiz."""

    bank_code: str
    bank_name: str
    rate: BankRate
    fetched_at: datetime   # UTC


def _require_aware(value: datetime, name: str) -> None:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{name} vaqt mintaqasi bilan bo'lishi kerak: {value!r}")


class BankRepository:
    """`banks` va `bank_rates` jadvallari bilan ishlash."""

    def __init__(self, db: Database) -> None:
        self._db = db

    async def sync_banks(self, banks: list[BankSource]) -> None:
        """`banks` jadvalini sozlamaga (sources.py) moslaydi.

        Yangi bank qo'shiladi, nomi va tartibi yangilanadi. Sozlamadan olib tashlangan
        bank o'chirilmaydi (kurslari saqlanadi), faqat `position = NULL` bo'ladi va
        `latest()` uni qaytarmaydi.
        """
        connection = self._db.connection
        try:
            await connection.execute("UPDATE banks SET position = NULL")
            await connection.executemany(
                """
                INSERT INTO banks (code, name, position) VALUES (?, ?, ?)
                ON CONFLICT (code) DO UPDATE SET
                    name = excluded.name,
                    position = excluded.position
                """,
                [(bank.code, bank.name, index) for index, bank in enumerate(banks)],
            )
            await connection.commit()
        except BaseException:
            await connection.rollback()
            raise

    async def save_rates(self, bank_code: str, rates: tuple[BankRate, ...] | list[BankRate],
                         fetched_at: datetime) -> None:
        """Bitta bankning kurslarini bitta tranzaksiyada saqlaydi (upsert).

        Javobda bo'lmagan valyutaning eski kursi o'zgarmaydi.
        """
        _require_aware(fetched_at, "fetched_at")
        for rate in rates:
            _require_aware(rate.updated_at, "updated_at")

        connection = self._db.connection
        async with connection.execute("SELECT id FROM banks WHERE code = ?", (bank_code,)) as cursor:
            row = await cursor.fetchone()
        if row is None:
            raise ValueError(f"Noma'lum bank: {bank_code!r} (avval sync_banks chaqiring)")
        bank_id = row[0]

        # Bir xil ko'rinish (soniyagacha, UTC): matn sifatida solishtirish (MAX) to'g'ri ishlaydi
        fetched = fetched_at.astimezone(timezone.utc).isoformat(timespec="seconds")
        try:
            await connection.executemany(
                """
                INSERT INTO bank_rates (bank_id, currency, buy, sell, bank_updated_at, fetched_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT (bank_id, currency) DO UPDATE SET
                    buy = excluded.buy,
                    sell = excluded.sell,
                    bank_updated_at = excluded.bank_updated_at,
                    fetched_at = excluded.fetched_at
                """,
                [
                    (bank_id, rate.currency, str(rate.buy), str(rate.sell),
                     rate.updated_at.isoformat(timespec="seconds"), fetched)
                    for rate in rates
                ],
            )
            await connection.commit()
        except BaseException:
            await connection.rollback()
            raise

    async def latest(self, currency: str) -> list[StoredRate]:
        """Bitta valyuta bo'yicha har bir bankning oxirgi kursi, sources.py tartibida.

        Sozlamadan olib tashlangan banklar qaytarilmaydi. Eskirganlik bu yerda
        tekshirilmaydi (bu xizmatning ishi).
        """
        async with self._db.connection.execute(
            """
            SELECT b.code, b.name, r.currency, r.buy, r.sell, r.bank_updated_at, r.fetched_at
            FROM bank_rates AS r
            JOIN banks AS b ON b.id = r.bank_id
            WHERE r.currency = ? AND b.position IS NOT NULL
            ORDER BY b.position
            """,
            (currency,),
        ) as cursor:
            rows = await cursor.fetchall()

        return [
            StoredRate(
                bank_code=code,
                bank_name=name,
                rate=BankRate(
                    currency=cur,
                    buy=Decimal(buy),
                    sell=Decimal(sell),
                    updated_at=datetime.fromisoformat(updated),
                ),
                fetched_at=datetime.fromisoformat(fetched),
            )
            for code, name, cur, buy, sell, updated, fetched in rows
        ]

    async def last_fetched(self) -> dict[str, datetime]:
        """Har bir bank kurslari oxirgi marta qachon olingan (UTC). Hech olinmagan bank yo'q."""
        async with self._db.connection.execute(
            """
            SELECT b.code, MAX(r.fetched_at)
            FROM bank_rates AS r
            JOIN banks AS b ON b.id = r.bank_id
            GROUP BY b.code
            """
        ) as cursor:
            rows = await cursor.fetchall()
        return {code: datetime.fromisoformat(fetched) for code, fetched in rows}
