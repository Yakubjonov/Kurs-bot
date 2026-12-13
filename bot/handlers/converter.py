"""Hisoblash: so'm, dollar, yevro va rubl o'rtasida."""

import logging
import re
from decimal import Decimal, InvalidOperation

from aiogram import F, Router, html
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message

from bot.filters import MenuButton
from bot.i18n import DEFAULT_LANGUAGE, t
from bot.keyboards import AmountChoice, all_banks_button, amount_choice_menu
from bot.services.banks.offers import (
    BankOffer,
    buy_currency_cost,
    buy_with_som,
    sell_currency,
    sell_for_som,
)
from bot.services.banks.service import BankBoard, BankRatesService
from bot.services.cbu_api import CURRENCIES, CbuApiError, Rate, fetch_rates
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

# Eng yaxshi narxdagi banklar shundan ko'p bo'lsa, qolgani "+N" (javob ekranga sig'sin)
MAX_BANK_NAMES = 2

# Telefonda bir qatorga sig'adigan belgilar (11.7); uzun fe'lli qator shundan bo'linadi
LINE_WIDTH = 33

# Fe'l ostidagi qatorlar chekinishi (bank_offer matnidagi bilan bir xil)
INDENT = "     "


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


def bank_names(names: tuple[str, ...], lang: str = DEFAULT_LANGUAGE) -> str:
    """"NBU, Hamkorbank" — ko'pi bilan MAX_BANK_NAMES ta, qolgani "+N"."""
    shown = ", ".join(html.quote(name) for name in names[:MAX_BANK_NAMES])
    hidden = len(names) - MAX_BANK_NAMES
    if hidden > 0:
        shown += " " + t(lang, "convert.more_banks", count=hidden)
    return shown


def _has_rates(board: BankBoard | None) -> bool:
    """Bankda umuman kurs bormi (eskirgan bo'lsa ham)."""
    return board is not None and bool(board.quotes)


def visible_length(line: str) -> int:
    """Ekrandagi uzunlik: HTML teglarsiz, emoji "variation selector"isiz, boshidagi
    chekinishsiz (bo'sh joy Telegram shriftida harfdan ancha tor)."""
    return len(re.sub(r"<[^>]+>", "", line).replace("️", "").lstrip(" "))


def wrap_line(line: str, width: int = LINE_WIDTH) -> list[str]:
    """Uzun qatorni so'zlar orasidan bo'ladi; davomi INDENT bilan.

    Raqam ichidagi bo'sh joydan ("1 000 000") bo'linmaydi. Sig'adigan joy bo'lmasa,
    qator o'zgarmaydi.
    """
    lines = []
    while visible_length(line) > width:
        breaks = [
            i for i, char in enumerate(line)
            if char == " " and i > 0 and line[i - 1] not in " "
            and not (line[i - 1].isdigit() and line[i + 1 : i + 2].isdigit())
            and visible_length(line[:i]) <= width
        ]
        if not breaks:
            break
        lines.append(line[: breaks[-1]])
        line = INDENT + line[breaks[-1] + 1 :]
    return [*lines, line]


def _offer_lines(key: str, amount_text: str, offer: BankOffer, currency: str,
                 lang: str) -> list[str]:
    """Fe'lli qator, uning ostida raqam va banklar:
    "💰 100 $ sotsangiz, olasiz:" + "     1 215 000 so'm — NBU"."""
    return [
        *wrap_line(t(lang, key, amount=amount_text)),
        t(lang, "convert.bank_offer", value=money(offer.value, currency, lang),
          banks=bank_names(offer.banks, lang)),
    ]


def _bank_block(
    amount: Decimal, source: str, target: str | None, boards: dict[str, BankBoard], lang: str
) -> list[str]:
    """"🏦 Banklarda" bloki. Bo'sh ro'yxat: ko'rsatadigan narsa yo'q (javob bugungidek).

    - so'm, valyuta so'ralmagan ("1 mln"): uchala valyuta uchun faqat "olish";
    - valyuta → so'm ("100 $"): avval sotish, keyin olish (teskari);
    - so'm → valyuta ("1 mln necha dollar"): avval olish, keyin sotish (teskari);
    - valyuta → valyuta: blok yo'q (12-bosqich qarori, 1-savol: A).
    Eski kurs bilan hisoblanmaydi: yangi kurs yo'q bo'lsa, bitta ⚠️ qator.
    """
    no_fresh = [t(lang, "convert.no_fresh_banks")]

    if source == UZS and target is None:
        lines = []
        for code, board in boards.items():
            offer = buy_with_som(amount, board)
            if offer is not None:
                lines.append(t(lang, "convert.bank_buy_line", flag=CURRENCY_FLAGS[code],
                               value=money(offer.value, code, lang),
                               banks=bank_names(offer.banks, lang)))
        if lines:
            return [t(lang, "convert.banks_buy_header"), *lines]
        return no_fresh if any(_has_rates(board) for board in boards.values()) else []

    if (source == UZS) == (target == UZS):
        return []   # valyutadan valyutaga (yoki bir xil valyuta)

    code = target if source == UZS else source
    board = boards.get(code)
    if not _has_rates(board):
        return []
    amount_text = describe(amount, source, lang)
    if source == UZS:
        steps = [("convert.bank_buy_som", buy_with_som(amount, board), code),
                 ("convert.bank_sell_som", sell_for_som(amount, board), code)]
    else:
        steps = [("convert.bank_sell_fx", sell_currency(amount, board), UZS),
                 ("convert.bank_buy_fx", buy_currency_cost(amount, board), UZS)]

    lines = [t(lang, "convert.banks_header")]
    for key, offer, currency in steps:
        if offer is not None:
            lines += _offer_lines(key, amount_text, offer, currency, lang)
    return lines if len(lines) > 1 else no_fresh


def render_conversion(
    amount: Decimal,
    source: str,
    target: str | None,
    rates: dict[str, Rate],
    lang: str = DEFAULT_LANGUAGE,
    boards: dict[str, BankBoard] | None = None,
) -> str:
    """Hisoblash natijasini Telegram xabari ko'rinishiga keltiradi.

    `boards`: valyuta -> banklardagi kurslar (BankRatesService.get). None yoki bo'sh bo'lsa,
    "🏦 Banklarda" bloki chiqmaydi.
    """
    lines = []
    # "100 000" (so'm, so'ralgan valyuta yo'q): uchala valyuta teng ko'rsatiladi
    if target is None and source == UZS:
        lines += [_entered(f"<b>{describe(amount, UZS, lang)}</b>", lang), "",
                  t(lang, "convert.cbu_header")]
        for code in rates:
            value = convert(amount, UZS, code, rates)
            lines.append(f"{CURRENCY_FLAGS[code]} <b>{money(value, code, lang)}</b>")
        footer = _footer([], rates, lang)
    else:
        # Asosiy natija qalin; qolgan valyutalar ostida bitta qiya qatorda
        target = target or UZS
        main = convert(amount, source, target, rates)
        asked = f"{describe(amount, source, lang)} → {currency_sign(target, lang)}"
        lines += [
            _entered(f"<b>{asked}</b>", lang),
            "",
            t(lang, "convert.cbu_header"),
            f"{CURRENCY_FLAGS[target]} <b>{money(main, target, lang)}</b>",
        ]
        others = [code for code in (UZS, *rates) if code not in (source, target)]
        if others:
            parts = [f"{CURRENCY_FLAGS[code]} {money(convert(amount, source, code, rates), code, lang)}"
                     for code in others]
            lines.append("<i>" + " · ".join(parts) + "</i>")
        footer = _footer([source, target], rates, lang)

    bank = _bank_block(amount, source, target, boards or {}, lang)
    if bank:
        lines += ["", *bank]
    return "\n".join(lines + [""] + footer)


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


async def load_boards(bank_rates: BankRatesService | None) -> dict[str, BankBoard]:
    """Banklardagi kurslar (bazadan, internetsiz). Xato bo'lsa — bo'sh: hisoblash buzilmaydi."""
    if bank_rates is None:
        return {}
    try:
        return {code: await bank_rates.get(code) for code in CURRENCIES}
    except Exception:  # noqa: BLE001 - bank qismi asosiy hisoblashni yiqitmasligi kerak
        logger.exception("Bank kurslarini o'qib bo'lmadi: hisoblash bank blokisiz")
        return {}


def banks_currency(source: str, target: str | None) -> str:
    """[🏦 Barcha banklar] qaysi valyutani ochadi: juftlikdagi valyuta.

    "100 $" → USD; "1 mln necha evro" → EUR; "100 € necha dollar" → EUR (berilgani);
    "1 mln" (valyuta so'ralmagan) → USD.
    """
    if source != UZS:
        return source
    if target is not None and target != UZS:
        return target
    return USD


def banks_markup(
    source: str, target: str | None, boards: dict[str, BankBoard], lang: str
) -> InlineKeyboardMarkup | None:
    """Tugma faqat bank ma'lumoti bor bo'lsa (eskirgan bo'lsa ham); yo'q bo'lsa — None."""
    if not any(_has_rates(board) for board in boards.values()):
        return None
    return all_banks_button(banks_currency(source, target), lang)


async def build_result(
    amount: Decimal,
    source: str,
    target: str | None,
    lang: str = DEFAULT_LANGUAGE,
    bank_rates: BankRatesService | None = None,
) -> tuple[str, InlineKeyboardMarkup | None]:
    """Kurslarni olib, hisoblash natijasi va [🏦 Barcha banklar] tugmasini qaytaradi."""
    try:
        rates = await fetch_rates()
    except CbuApiError:
        logger.exception("Kurslarni olib bo'lmadi")
        entered = _entered(f"<b>{describe(amount, source, lang)}</b>", lang)
        return f"{entered}\n\n{t(lang, 'common.rates_unavailable')}", None
    boards = await load_boards(bank_rates)
    text = render_conversion(amount, source, target, rates, lang, boards)
    return text, banks_markup(source, target, boards, lang)


# --- Handler'lar -------------------------------------------------------------

@router.message(MenuButton("convert"))
async def ask_amount(message: Message, lang: str = DEFAULT_LANGUAGE) -> None:
    """Summani qanday yozishni tushuntiradi."""
    await message.answer(t(lang, "convert.intro") + "\n\n" + t(lang, "convert.examples"))


@router.message(F.text, ~F.text.startswith("/"))
async def convert_text(
    message: Message,
    lang: str = DEFAULT_LANGUAGE,
    bank_rates: BankRatesService | None = None,   # aiogram beradi (main.py: dp["bank_rates"])
) -> None:
    """Foydalanuvchi yozgan summani hisoblaydi (banklardagi eng yaxshi narx bilan)."""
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

    text, markup = await build_result(
        parsed.amount, parsed.currency or UZS, parsed.target, lang, bank_rates
    )
    await message.answer(text, reply_markup=markup)


@router.callback_query(AmountChoice.filter())
async def on_amount_choice(
    callback: CallbackQuery,
    callback_data: AmountChoice,
    lang: str = DEFAULT_LANGUAGE,
    bank_rates: BankRatesService | None = None,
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
    text, markup = await build_result(amount, callback_data.currency, target, lang, bank_rates)
    if isinstance(callback.message, Message):
        try:
            # Tanlov tugmalari o'rniga [🏦 Barcha banklar] (ma'lumot bo'lmasa — tugmasiz)
            await callback.message.edit_text(text, reply_markup=markup)
        except TelegramBadRequest as error:
            # Tugma ikki marta tez bosilsa, matn allaqachon shu: bu xato emas
            if "message is not modified" not in str(error):
                raise
