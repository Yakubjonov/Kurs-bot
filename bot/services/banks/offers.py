"""Banklardagi eng yaxshi narx bo'yicha hisob (12-bosqich: "aqlli" hisoblash).

Toza funksiyalar: faqat raqamlar, Telegram va internetsiz. Eng yaxshi narxni
BankRatesService.get tanlab beradi (faqat 24 soatdan yosh kurslar, tenglikda hamma banklar);
bu yerda faqat ko'paytirish va bo'lish. Yaxlitlash ko'rsatishda (converter.money).

Hamma narx foydalanuvchi nuqtai nazaridan (service.customer_prices):
    to_buy  — valyuta OLISH narxi (1 birlik uchun to'laydigan so'm);
    to_sell — valyutani SOTISH narxi (1 birlik uchun oladigan so'm).

Misol (NBU 12 150 / 12 240, Hamkorbank 12 130 / 12 240):
    sell_currency(100, board)        -> 1 215 000 so'm   (NBU)
    buy_currency_cost(100, board)    -> 1 224 000 so'm   (NBU, Hamkorbank)
    buy_with_som(1 000 000, board)   -> 81,70 $          (NBU, Hamkorbank)
    sell_for_som(1 000 000, board)   -> 82,30 $          (NBU)
"""

from dataclasses import dataclass
from decimal import Decimal

from bot.services.banks.service import BankBoard, BankQuote


@dataclass(frozen=True)
class BankOffer:
    """Eng yaxshi narxdagi natija."""

    value: Decimal               # so'm yoki valyuta (hisobga qarab)
    banks: tuple[str, ...]       # shu narxdagi banklar nomi (tenglikda hammasi)


def _offer(quotes: tuple[BankQuote, ...], value: Decimal) -> BankOffer:
    return BankOffer(value=value, banks=tuple(quote.bank_name for quote in quotes))


def sell_currency(amount: Decimal, board: BankBoard) -> BankOffer | None:
    """`amount` valyutani sotsangiz, qancha so'm olasiz (eng qimmat sotish narxi)."""
    if not board.best_to_sell:
        return None
    return _offer(board.best_to_sell, amount * board.best_to_sell[0].prices.to_sell)


def buy_currency_cost(amount: Decimal, board: BankBoard) -> BankOffer | None:
    """`amount` valyuta olish uchun qancha so'm to'laysiz (eng arzon olish narxi)."""
    if not board.cheapest_to_buy:
        return None
    return _offer(board.cheapest_to_buy, amount * board.cheapest_to_buy[0].prices.to_buy)


def buy_with_som(som: Decimal, board: BankBoard) -> BankOffer | None:
    """`som` so'mga qancha valyuta olasiz (eng arzon olish narxi)."""
    if not board.cheapest_to_buy:
        return None
    return _offer(board.cheapest_to_buy, som / board.cheapest_to_buy[0].prices.to_buy)


def sell_for_som(som: Decimal, board: BankBoard) -> BankOffer | None:
    """`som` so'm olish uchun qancha valyuta sotasiz (eng qimmat sotish narxi)."""
    if not board.best_to_sell:
        return None
    return _offer(board.best_to_sell, som / board.best_to_sell[0].prices.to_sell)
