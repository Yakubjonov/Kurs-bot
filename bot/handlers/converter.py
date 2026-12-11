"""Hisoblash: so'mni valyutaga va valyutani so'mga."""

import logging
from decimal import Decimal, InvalidOperation

from aiogram import F, Router, html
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
    "valyutani so'mga"
)

ERROR_TEXTS = {
    ErrorKind.NO_NUMBER: "Xabarda summa topilmadi.",
    ErrorKind.MANY_NUMBERS: "Bir nechta son yozilgan. Bitta summa yozing.",
    ErrorKind.BAD_NUMBER: (
        "Sonni tushunmadim. Ming ajratgichdan keyin roppa-rosa 3 ta raqam bo'ladi: "
        "<code>100.000</code>, <code>1 000 000</code>."
    ),
    ErrorKind.UNKNOWN_WORD: "«{detail}» so'zini tushunmadim.",
    ErrorKind.MANY_CURRENCIES: "Bir nechta valyuta yozilgan. Bittasini qoldiring.",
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


# --- Matn tayyorlash ---------------------------------------------------------

def describe(amount: Decimal, currency: str) -> str:
    """'100 000 so'm', '100 $' ko'rinishidagi matn."""
    return f"{format_amount(amount)} {CURRENCY_SIGNS[currency]}"


def _entered(text: str) -> str:
    return f"📥 Siz kiritdingiz: {text}"


def _format_result(value: Decimal) -> str:
    """Valyutadagi natija: 1 dan kichik bo'lsa ko'proq xona (0,0008)."""
    return format_number(value, 2 if value >= 1 else 4)


def _source(rate: Rate) -> str:
    return f"<i>Markaziy bank kursi, {rate.date:%d.%m.%Y}</i>"


def render_from_uzs(amount: Decimal, rates: dict[str, Rate]) -> str:
    """So'm -> USD, EUR, RUB."""
    lines = [_entered(f"<b>{describe(amount, UZS)}</b>"), ""]
    for code, rate in rates.items():
        value = amount / rate.per_unit
        lines.append(
            f"{CURRENCY_FLAGS[code]} <b>{_format_result(value)}</b> {CURRENCY_SIGNS[code]}"
        )
    any_rate = next(iter(rates.values()))
    lines += ["", _source(any_rate)]
    return "\n".join(lines)


def render_to_uzs(amount: Decimal, currency: str, rates: dict[str, Rate]) -> str:
    """Valyuta -> so'm."""
    rate = rates[currency]
    return "\n".join([
        _entered(f"<b>{describe(amount, currency)}</b>"),
        "",
        f"{CURRENCY_FLAGS[UZS]} <b>{format_amount(amount * rate.per_unit)}</b> so'm",
        "",
        f"<i>1 {currency} = {format_number(rate.per_unit)} so'm</i>",
        _source(rate),
    ])


def render_error(text: str, error: ParseError) -> str:
    """Xato sababi va to'g'ri yozish namunalari."""
    reason = ERROR_TEXTS[error.kind].format(detail=html.quote(error.detail or ""))
    shown = text if len(text) <= MAX_ECHO_LENGTH else text[:MAX_ECHO_LENGTH] + "…"
    return f"{_entered(html.quote(shown))}\n\n❌ {reason}\n\n{EXAMPLES}"


async def build_result(amount: Decimal, currency: str) -> str:
    """Kurslarni olib, hisoblash natijasini qaytaradi."""
    try:
        rates = await fetch_rates()
    except CbuApiError:
        logger.exception("Kurslarni olib bo'lmadi")
        return f"{_entered(f'<b>{describe(amount, currency)}</b>')}\n\n{RATES_UNAVAILABLE}"

    if currency == UZS:
        return render_from_uzs(amount, rates)
    return render_to_uzs(amount, currency, rates)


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
        await message.answer(render_error(text, error))
        return

    if parsed.currency is None and parsed.amount < AMBIGUOUS_BELOW:
        await message.answer(
            f"{_entered(f'<b>{format_amount(parsed.amount)}</b>')} (valyuta yozilmagan)\n\n"
            "🤔 Qaysi birini nazarda tutdingiz?",
            reply_markup=amount_choice_menu(parsed.amount),
        )
        return

    await message.answer(await build_result(parsed.amount, parsed.currency or UZS))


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
        or not MIN_AMOUNT <= amount <= MAX_AMOUNT
    ):
        await callback.answer("Tugma eskirgan. Summani qaytadan yozing.", show_alert=True)
        return

    await callback.answer()
    text = await build_result(amount, callback_data.currency)
    if isinstance(callback.message, Message):
        await callback.message.edit_text(text)
