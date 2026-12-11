"""Hisoblash: so'm, dollar, yevro va rubl o'rtasida."""

import logging
from decimal import Decimal, InvalidOperation

from aiogram import F, Router, html
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, Message

from bot.filters import MenuButton
from bot.i18n import DEFAULT_LANGUAGE, t
from bot.keyboards import AmountChoice, amount_choice_menu
from bot.services.cbu_api import CbuApiError, Rate, fetch_rates
from bot.utils.formatting import (
    CURRENCY_FLAGS,
    currency_sign,
    format_amount,
    format_date,
    format_number,
)
from bot.utils.parser import (
    EUR,
    MAX_AMOUNT,
    MIN_AMOUNT,
    RUB,
    USD,
    UZS,
    ParseError,
    parse_amount,
)
from bot.utils.unrecognized import log_unrecognized

logger = logging.getLogger(__name__)

router = Router(name="converter")

KNOWN_CURRENCIES = (UZS, USD, EUR, RUB)

# Valyuta yozilmagan va summa shundan kichik bo'lsa, foydalanuvchidan so'raymiz
AMBIGUOUS_BELOW = Decimal(1000)

# Xato xabarida foydalanuvchi matnining eng ko'p shuncha belgisi ko'rsatiladi
MAX_ECHO_LENGTH = 100


# --- Hisoblash ---------------------------------------------------------------

def convert(amount: Decimal, source: str, target: str, rates: dict[str, Rate]) -> Decimal:
    """Summani bir valyutadan boshqasiga o'tkazadi (so'm orqali)."""
    in_uzs = amount if source == UZS else amount * rates[source].per_unit
    return in_uzs if target == UZS else in_uzs / rates[target].per_unit


# --- Matn tayyorlash ---------------------------------------------------------

def describe(amount: Decimal, currency: str, lang: str = DEFAULT_LANGUAGE) -> str:
    """'100 000 so'm', '100 $' ko'rinishidagi matn."""
    return f"{format_amount(amount, lang)} {currency_sign(currency, lang)}"


def money(value: Decimal, currency: str, lang: str = DEFAULT_LANGUAGE) -> str:
    """Natija: so'm butun songacha, valyuta 2 xona (1 dan kichik bo'lsa 4 xona)."""
    if currency == UZS:
        return describe(value, UZS, lang)
    decimals = 2 if value >= 1 else 4
    return f"{format_number(value, decimals, lang)} {currency_sign(currency, lang)}"


def _entered(text: str, lang: str) -> str:
    return t(lang, "convert.entered", text=text)


def _footer(currencies: list[str], rates: dict[str, Rate], lang: str) -> list[str]:
    """Hisobda ishlatilgan kurslar va sana."""
    lines = [
        "<i>"
        + t(
            lang,
            "convert.rate_line",
            code=code,
            rate=format_number(rates[code].per_unit, lang=lang),
            uzs=currency_sign(UZS, lang),
        )
        + "</i>"
        for code in currencies
        if code != UZS
    ]
    any_rate = next(iter(rates.values()))
    day = format_date(any_rate.date, lang)
    return lines + [f"<i>{t(lang, 'convert.rates_date', date=day)}</i>"]


def render_conversion(
    amount: Decimal,
    source: str,
    target: str | None,
    rates: dict[str, Rate],
    lang: str = DEFAULT_LANGUAGE,
) -> str:
    """Hisoblash natijasini Telegram xabari ko'rinishiga keltiradi."""
    # "100 000" (so'm, so'ralgan valyuta yo'q): uchala valyuta teng ko'rsatiladi
    if target is None and source == UZS:
        lines = [_entered(f"<b>{describe(amount, UZS, lang)}</b>", lang), ""]
        for code in rates:
            value = convert(amount, UZS, code, rates)
            lines.append(f"{CURRENCY_FLAGS[code]} <b>{money(value, code, lang)}</b>")
        return "\n".join(lines + [""] + _footer([], rates, lang))

    # Aks holda: asosiy natija tepada qalin, qolganlari pastda qiya harflarda
    target = target or UZS
    main = convert(amount, source, target, rates)
    asked = f"{describe(amount, source, lang)} → {currency_sign(target, lang)}"
    lines = [
        _entered(f"<b>{asked}</b>", lang),
        "",
        f"{CURRENCY_FLAGS[target]} <b>{money(main, target, lang)}</b>",
    ]

    others = [code for code in (UZS, *rates) if code not in (source, target)]
    if others:
        lines += ["", f"<i>{t(lang, 'convert.others')}</i>"]
        lines += [
            f"<i>{CURRENCY_FLAGS[code]} "
            f"{money(convert(amount, source, code, rates), code, lang)}</i>"
            for code in others
        ]

    return "\n".join(lines + [""] + _footer([source, target], rates, lang))


def render_error(text: str, error: ParseError, lang: str = DEFAULT_LANGUAGE) -> str:
    """Xato sababi va to'g'ri yozish namunalari."""
    reason = _error_reason(error, lang)
    shown = text if len(text) <= MAX_ECHO_LENGTH else text[:MAX_ECHO_LENGTH] + "…"
    examples = t(lang, "convert.examples")
    return f"{_entered(html.quote(shown), lang)}\n\n❌ {reason}\n\n{examples}"


def _error_reason(error: ParseError, lang: str) -> str:
    """Xato turi bo'yicha matn (kalit = ErrorKind qiymati, masalan "unknown_word").

    str.format ortiqcha o'zgaruvchilarga e'tibor bermaydi: hammasini beramiz,
    har bir matn o'ziga keraklisini oladi.
    """
    params = {
        "word": html.quote(error.detail or ""),
        "min": format_number(MIN_AMOUNT, lang=lang),
        "max": format_amount(MAX_AMOUNT, lang),
    }
    return t(lang, f"convert.errors.{error.kind.value}", **params)


async def build_result(
    amount: Decimal, source: str, target: str | None, lang: str = DEFAULT_LANGUAGE
) -> str:
    """Kurslarni olib, hisoblash natijasini qaytaradi."""
    try:
        rates = await fetch_rates()
    except CbuApiError:
        logger.exception("Kurslarni olib bo'lmadi")
        entered = _entered(f"<b>{describe(amount, source, lang)}</b>", lang)
        return f"{entered}\n\n{t(lang, 'common.rates_unavailable')}"
    return render_conversion(amount, source, target, rates, lang)


# --- Handler'lar -------------------------------------------------------------

@router.message(MenuButton("convert"))
async def ask_amount(message: Message, lang: str = DEFAULT_LANGUAGE) -> None:
    """Summani qanday yozishni tushuntiradi."""
    await message.answer(t(lang, "convert.intro") + "\n\n" + t(lang, "convert.examples"))


@router.message(F.text, ~F.text.startswith("/"))
async def convert_text(message: Message, lang: str = DEFAULT_LANGUAGE) -> None:
    """Foydalanuvchi yozgan summani hisoblaydi."""
    text = message.text or ""
    try:
        parsed = parse_amount(text)
    except ParseError as error:
        log_unrecognized(text, error.kind.value, lang)
        await message.answer(render_error(text, error, lang))
        return

    if parsed.currency is None and parsed.amount < AMBIGUOUS_BELOW:
        asked = f" → {currency_sign(parsed.target, lang)}" if parsed.target else ""
        entered = _entered(f"<b>{format_amount(parsed.amount, lang)}{asked}</b>", lang)
        await message.answer(
            f"{entered} {t(lang, 'convert.no_currency')}\n\n{t(lang, 'convert.which')}",
            reply_markup=amount_choice_menu(parsed.amount, parsed.target, lang),
        )
        return

    await message.answer(
        await build_result(parsed.amount, parsed.currency or UZS, parsed.target, lang)
    )


@router.callback_query(AmountChoice.filter())
async def on_amount_choice(
    callback: CallbackQuery, callback_data: AmountChoice, lang: str = DEFAULT_LANGUAGE
) -> None:
    """Inline tugmadagi tanlov bo'yicha hisoblaydi."""
    try:
        amount = Decimal(callback_data.amount)
    except InvalidOperation:
        amount = None

    # Tugma ma'lumoti Telegram orqali keladi: unga ko'r-ko'rona ishonmaymiz
    if (
        amount is None
        or not amount.is_finite()
        or callback_data.currency not in KNOWN_CURRENCIES
        or callback_data.target not in ("", *KNOWN_CURRENCIES)
        or not MIN_AMOUNT <= amount <= MAX_AMOUNT
    ):
        await callback.answer(t(lang, "common.old_button"), show_alert=True)
        return

    await callback.answer()
    target = callback_data.target or None
    if target == callback_data.currency:
        target = None
    text = await build_result(amount, callback_data.currency, target, lang)
    if isinstance(callback.message, Message):
        try:
            await callback.message.edit_text(text)
        except TelegramBadRequest as error:
            # Tugma ikki marta tez bosilsa, matn allaqachon shu: bu xato emas
            if "message is not modified" not in str(error):
                raise
