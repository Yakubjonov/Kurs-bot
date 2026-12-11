"""Hisoblash: so'm, dollar, yevro va rubl o'rtasida."""

import logging
from decimal import Decimal, InvalidOperation

from aiogram import F, Router, html
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, Message

from bot.keyboards import BTN_CONVERT, AmountChoice, amount_choice_menu
from bot.services.cbu_api import CbuApiError, Rate, fetch_rates
from bot.utils.formatting import (
    CURRENCY_FLAGS,
    CURRENCY_SIGNS,
    format_amount,
    format_number,
)
from bot.utils.parser import (
    MAX_AMOUNT,
    MIN_AMOUNT,
    UZS,
    ErrorKind,
    ParseError,
    parse_amount,
)
from bot.utils.unrecognized import log_unrecognized

logger = logging.getLogger(__name__)

router = Router(name="converter")

# Valyuta yozilmagan va summa shundan kichik bo'lsa, foydalanuvchidan so'raymiz
AMBIGUOUS_BELOW = Decimal(1000)

# Xato xabarida foydalanuvchi matnining eng ko'p shuncha belgisi ko'rsatiladi
MAX_ECHO_LENGTH = 100

EXAMPLES = (
    "✍️ <b>Masalan:</b>\n"
    "• <code>100 000</code>, <code>250 ming</code>, <code>1,5 mln</code> — "
    "so'mni valyutaga\n"
    "• <code>100 $</code>, <code>50 евро</code>, <code>1000 руб</code> — "
    "valyutani so'mga\n"
    "• <code>100 ming necha dollar</code>, <code>100 dollar necha evro</code>"
)

ERROR_TEXTS = {
    ErrorKind.NO_NUMBER: "Xabarda summa topilmadi.",
    ErrorKind.MANY_NUMBERS: "Bir nechta son yozilgan. Bitta summa yozing.",
    ErrorKind.BAD_NUMBER: (
        "Sonni tushunmadim. Ming ajratgichdan keyin roppa-rosa 3 ta raqam bo'ladi: "
        "<code>100.000</code>, <code>1 000 000</code>."
    ),
    ErrorKind.UNKNOWN_WORD: "«{detail}» so'zini tushunmadim.",
    ErrorKind.MANY_CURRENCIES: "Valyutalar juda ko'p. Masalan: <code>100 dollar necha so'm</code>.",
    ErrorKind.MANY_MULTIPLIERS: "«ming», «mln» kabi so'zlardan faqat bittasini yozing.",
    ErrorKind.NEGATIVE: "Summa manfiy bo'lishi mumkin emas.",
    ErrorKind.ZERO: "Summa 0 dan katta bo'lishi kerak.",
    ErrorKind.TOO_SMALL: f"Summa juda kichik. Eng kami: {format_number(MIN_AMOUNT)}.",
    ErrorKind.TOO_LARGE: f"Summa juda katta. Eng ko'pi: {format_amount(MAX_AMOUNT)}.",
}

RATES_UNAVAILABLE = (
    "😔 Markaziy bank saytidan kurslarni olib bo'lmadi.\n"
    "Birozdan keyin qayta urinib ko'ring."
)


# --- Hisoblash ---------------------------------------------------------------

def convert(amount: Decimal, source: str, target: str, rates: dict[str, Rate]) -> Decimal:
    """Summani bir valyutadan boshqasiga o'tkazadi (so'm orqali)."""
    in_uzs = amount if source == UZS else amount * rates[source].per_unit
    return in_uzs if target == UZS else in_uzs / rates[target].per_unit


# --- Matn tayyorlash ---------------------------------------------------------

def describe(amount: Decimal, currency: str) -> str:
    """'100 000 so'm', '100 $' ko'rinishidagi matn."""
    return f"{format_amount(amount)} {CURRENCY_SIGNS[currency]}"


def money(value: Decimal, currency: str) -> str:
    """Natija: so'm butun songacha, valyuta 2 xona (1 dan kichik bo'lsa 4 xona)."""
    if currency == UZS:
        return describe(value, UZS)
    return f"{format_number(value, 2 if value >= 1 else 4)} {CURRENCY_SIGNS[currency]}"


def _entered(text: str) -> str:
    return f"📥 Siz kiritdingiz: {text}"


def _footer(currencies: list[str], rates: dict[str, Rate]) -> list[str]:
    """Hisobda ishlatilgan kurslar va sana."""
    lines = [
        f"<i>1 {code} = {format_number(rates[code].per_unit)} so'm</i>"
        for code in currencies
        if code != UZS
    ]
    any_rate = next(iter(rates.values()))
    return lines + [f"<i>Markaziy bank kursi, {any_rate.date:%d.%m.%Y}</i>"]


def render_conversion(
    amount: Decimal, source: str, target: str | None, rates: dict[str, Rate]
) -> str:
    """Hisoblash natijasini Telegram xabari ko'rinishiga keltiradi."""
    # "100 000" (so'm, so'ralgan valyuta yo'q): uchala valyuta teng ko'rsatiladi
    if target is None and source == UZS:
        lines = [_entered(f"<b>{describe(amount, UZS)}</b>"), ""]
        for code in rates:
            value = convert(amount, UZS, code, rates)
            lines.append(f"{CURRENCY_FLAGS[code]} <b>{money(value, code)}</b>")
        return "\n".join(lines + [""] + _footer([], rates))

    # Aks holda: asosiy natija tepada qalin, qolganlari pastda qiya harflarda
    target = target or UZS
    main = convert(amount, source, target, rates)
    lines = [
        _entered(f"<b>{describe(amount, source)} → {CURRENCY_SIGNS[target]}</b>"),
        "",
        f"{CURRENCY_FLAGS[target]} <b>{money(main, target)}</b>",
    ]

    others = [code for code in (UZS, *rates) if code not in (source, target)]
    if others:
        lines += ["", "<i>Boshqa valyutalarda:</i>"]
        lines += [
            f"<i>{CURRENCY_FLAGS[code]} {money(convert(amount, source, code, rates), code)}</i>"
            for code in others
        ]

    return "\n".join(lines + [""] + _footer([source, target], rates))


def render_error(text: str, error: ParseError) -> str:
    """Xato sababi va to'g'ri yozish namunalari."""
    reason = ERROR_TEXTS[error.kind].format(detail=html.quote(error.detail or ""))
    shown = text if len(text) <= MAX_ECHO_LENGTH else text[:MAX_ECHO_LENGTH] + "…"
    return f"{_entered(html.quote(shown))}\n\n❌ {reason}\n\n{EXAMPLES}"


async def build_result(amount: Decimal, source: str, target: str | None) -> str:
    """Kurslarni olib, hisoblash natijasini qaytaradi."""
    try:
        rates = await fetch_rates()
    except CbuApiError:
        logger.exception("Kurslarni olib bo'lmadi")
        return f"{_entered(f'<b>{describe(amount, source)}</b>')}\n\n{RATES_UNAVAILABLE}"
    return render_conversion(amount, source, target, rates)


# --- Handler'lar -------------------------------------------------------------

@router.message(F.text == BTN_CONVERT)
async def ask_amount(message: Message) -> None:
    """Summani qanday yozishni tushuntiradi."""
    await message.answer(
        "🔄 <b>Hisoblash</b>\n\nSummani yozing, men uni hisoblab beraman.\n\n" + EXAMPLES
    )


@router.message(F.text, ~F.text.startswith("/"))
async def convert_text(message: Message) -> None:
    """Foydalanuvchi yozgan summani hisoblaydi."""
    text = message.text or ""
    try:
        parsed = parse_amount(text)
    except ParseError as error:
        log_unrecognized(text, error.kind.value)
        await message.answer(render_error(text, error))
        return

    if parsed.currency is None and parsed.amount < AMBIGUOUS_BELOW:
        asked = f" → {CURRENCY_SIGNS[parsed.target]}" if parsed.target else ""
        await message.answer(
            f"{_entered(f'<b>{format_amount(parsed.amount)}{asked}</b>')} "
            "(valyuta yozilmagan)\n\n🤔 Qaysi birini nazarda tutdingiz?",
            reply_markup=amount_choice_menu(parsed.amount, parsed.target),
        )
        return

    await message.answer(
        await build_result(parsed.amount, parsed.currency or UZS, parsed.target)
    )


@router.callback_query(AmountChoice.filter())
async def on_amount_choice(callback: CallbackQuery, callback_data: AmountChoice) -> None:
    """Inline tugmadagi tanlov bo'yicha hisoblaydi."""
    try:
        amount = Decimal(callback_data.amount)
    except InvalidOperation:
        amount = None

    # Tugma ma'lumoti Telegram orqali keladi: unga ko'r-ko'rona ishonmaymiz
    if (
        amount is None
        or not amount.is_finite()
        or callback_data.currency not in CURRENCY_SIGNS
        or callback_data.target not in ("", *CURRENCY_SIGNS)
        or not MIN_AMOUNT <= amount <= MAX_AMOUNT
    ):
        await callback.answer("Tugma eskirgan. Summani qaytadan yozing.", show_alert=True)
        return

    await callback.answer()
    target = callback_data.target or None
    if target == callback_data.currency:
        target = None
    text = await build_result(amount, callback_data.currency, target)
    if isinstance(callback.message, Message):
        try:
            await callback.message.edit_text(text)
        except TelegramBadRequest as error:
            # Tugma ikki marta tez bosilsa, matn allaqachon shu: bu xato emas
            if "message is not modified" not in str(error):
                raise
