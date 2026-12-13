"""Bank kurslari: "🏦 Banklar" tugmasi, valyuta tugmalari (11.7) va hisoblash javobidagi
[🏦 Barcha banklar] (12.3).

Kurslar bazadan o'qiladi (BankRatesService.get): internetga murojaat yo'q, javob darhol.
Narxlar foydalanuvchi nuqtai nazaridan: "Olish" / "Sotish" (service.customer_prices).
"""

import logging
from datetime import datetime
from decimal import Decimal

from aiogram import Router, html
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, LinkPreviewOptions, Message

from bot.filters import MenuButton
from bot.i18n import DEFAULT_LANGUAGE, t
from bot.keyboards import BankCurrency, OpenBanks, bank_currency_menu
from bot.services.banks.base import TASHKENT, Freshness
from bot.services.banks.service import BankBoard, BankQuote, BankRatesService
from bot.services.cbu_api import CURRENCIES, cached_rates
from bot.utils.formatting import (
    currency_sign,
    format_amount,
    format_day_time,
    format_number,
    format_time,
)

logger = logging.getLogger(__name__)

router = Router(name="banks")

DEFAULT_CURRENCY = "USD"     # "🏦 Banklar" bosilganda valyuta so'ralmaydi
BANKUZ_LINK = '<a href="https://bank.uz/currency">bank.uz</a>'
NO_PREVIEW = LinkPreviewOptions(is_disabled=True)   # havola ostida katta rasm chiqmasin


def format_updated(quote: BankQuote, now: datetime, lang: str = DEFAULT_LANGUAGE) -> str:
    """Kurs qachon yangilangan (Toshkent vaqtida).

    bugun: "🕒 14:31";  boshqa kun: "🕒 12.12 20:15";  eskirgan: "⚠️ 12.12 09:00".
    """
    moment = quote.rate.updated_at.astimezone(TASHKENT)
    if quote.freshness is Freshness.STALE:
        return t(lang, "banks.updated_stale", time=format_day_time(moment, lang))
    if moment.date() == now.astimezone(TASHKENT).date():
        return t(lang, "banks.updated", time=format_time(moment, lang))
    return t(lang, "banks.updated", time=format_day_time(moment, lang))


def _best_line(quotes: tuple[BankQuote, ...], price: Decimal, lang: str) -> str:
    """"     <b>NBU, Hamkorbank — 12 240 so'm</b>" (teng narxda hamma banklar)."""
    return t(
        lang,
        "banks.best_line",
        banks=", ".join(html.quote(quote.bank_name) for quote in quotes),
        price=format_amount(price, lang),
        uzs=currency_sign("UZS", lang),
    )


def format_board(board: BankBoard, cbu_rate: Decimal | None, lang: str = DEFAULT_LANGUAGE) -> str:
    """Bank kurslari xabari. `cbu_rate`: Markaziy bank kursi (None — qator chiqmaydi)."""
    if not board.quotes:
        # Bot endi ishga tushgan bo'lsa — "yuklanmoqda", aks holda — "olib bo'lmadi"
        return t(lang, "banks.unavailable" if board.ready else "banks.loading")

    code = board.currency
    lines = [t(lang, f"banks.{code}.title"), ""]

    # Eng yaxshi kurslar: faqat 24 soatdan yosh kurslardan (service.get tanlab bergan)
    if board.cheapest_to_buy:
        lines += [
            t(lang, f"banks.{code}.best_buy"),
            _best_line(board.cheapest_to_buy, board.cheapest_to_buy[0].prices.to_buy, lang),
            t(lang, f"banks.{code}.best_sell"),
            _best_line(board.best_to_sell, board.best_to_sell[0].prices.to_sell, lang),
        ]
    else:
        lines.append(t(lang, "banks.no_fresh"))
    lines.append("")

    # Har bank 2 qator; tartibni service.get belgilagan (yangilar arzonidan, eskilar pastda)
    for quote in board.quotes:
        lines.append(t(lang, "banks.bank_header", bank=html.quote(quote.bank_name),
                       updated=format_updated(quote, board.checked_at, lang)))
        lines.append(t(lang, "banks.prices",
                       to_buy=format_amount(quote.prices.to_buy, lang),
                       to_sell=format_amount(quote.prices.to_sell, lang)))
    lines.append("")

    if any(quote.freshness is Freshness.STALE for quote in board.quotes):
        lines.append(t(lang, "banks.stale_note"))
    if cbu_rate is not None:
        lines.append(t(lang, "banks.cbu", rate=format_number(cbu_rate, 2, lang),
                       uzs=currency_sign("UZS", lang)))
    lines += [t(lang, "banks.cash_only"), t(lang, "banks.source", bankuz=BANKUZ_LINK)]
    return "\n".join(lines)


def cbu_rate_for(currency: str) -> Decimal | None:
    """Markaziy bank kursi keshdan (internetsiz); kesh bo'lmasa — None."""
    rates = cached_rates()
    if rates is None or currency not in rates:
        return None
    return rates[currency].per_unit


async def build_reply(bank_rates: BankRatesService, currency: str, lang: str) -> str:
    board = await bank_rates.get(currency)
    return format_board(board, cbu_rate_for(currency), lang)


@router.message(MenuButton("banks"))
async def show_banks(
    message: Message, bank_rates: BankRatesService, lang: str = DEFAULT_LANGUAGE
) -> None:
    """Darhol dollar kursi; valyutani tugmalar bilan almashtirish mumkin."""
    await message.answer(
        await build_reply(bank_rates, DEFAULT_CURRENCY, lang),
        reply_markup=bank_currency_menu(DEFAULT_CURRENCY),
        link_preview_options=NO_PREVIEW,
    )


@router.callback_query(OpenBanks.filter())
async def on_open_banks(
    callback: CallbackQuery,
    callback_data: OpenBanks,
    bank_rates: BankRatesService,
    lang: str = DEFAULT_LANGUAGE,
) -> None:
    """Hisoblash javobidagi [🏦 Barcha banklar] (12.3): banklar ro'yxati **yangi xabarda**,
    hisoblash natijasi o'chib ketmaydi. Valyutani keyin shu xabarda almashtirish mumkin.

    Tugma hisoblash xabaridan olib tashlanadi (matn o'zgarmaydi): chat toza turadi va
    ikki marta bosilsa ikkinchi ro'yxat kelmaydi.
    """
    code = callback_data.code
    if code not in CURRENCIES or not isinstance(callback.message, Message):
        await callback.answer(t(lang, "common.old_button"), show_alert=True)
        return

    await callback.answer()
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except TelegramBadRequest as error:
        if "message is not modified" in str(error):
            return   # tugma allaqachon olingan: bu takroriy bosish, ro'yxat yuborilgan
        # Boshqa sabab (masalan, xabar juda eski): tugma qoladi, ro'yxat baribir yuboriladi
        logger.warning("Hisoblash xabaridan tugmani olib bo'lmadi: %s", error)
    await callback.message.answer(
        await build_reply(bank_rates, code, lang),
        reply_markup=bank_currency_menu(code),
        link_preview_options=NO_PREVIEW,
    )


@router.callback_query(BankCurrency.filter())
async def on_bank_currency(
    callback: CallbackQuery,
    callback_data: BankCurrency,
    bank_rates: BankRatesService,
    lang: str = DEFAULT_LANGUAGE,
) -> None:
    """Valyuta tugmasi: shu xabar tahrirlanadi (yangi xabar yuborilmaydi)."""
    code = callback_data.code
    # Tugma ma'lumoti Telegram orqali keladi: unga ko'r-ko'rona ishonmaymiz.
    # Juda eski xabar (48 soatdan ortiq) tahrirlanmaydi: u Message emas.
    if code not in CURRENCIES or not isinstance(callback.message, Message):
        await callback.answer(t(lang, "common.old_button"), show_alert=True)
        return

    await callback.answer()   # tugmadagi "soat" belgisi darhol yo'qolsin
    text = await build_reply(bank_rates, code, lang)
    try:
        await callback.message.edit_text(
            text, reply_markup=bank_currency_menu(code), link_preview_options=NO_PREVIEW
        )
    except TelegramBadRequest as error:
        # Tanlangan valyuta qayta bosildi va kurslar o'zgarmagan: bu xato emas
        if "message is not modified" not in str(error):
            raise
