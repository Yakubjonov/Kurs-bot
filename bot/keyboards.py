"""Bot tugmalari (klaviaturalar)."""

from decimal import Decimal

from aiogram.filters.callback_data import CallbackData
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

from bot.i18n import DEFAULT_LANGUAGE, LANGUAGES, t, translations
from bot.services.cbu_api import CURRENCIES as BANK_CURRENCIES
from bot.utils.formatting import CURRENCY_FLAGS, currency_sign, format_amount


def main_menu(lang: str = DEFAULT_LANGUAGE) -> ReplyKeyboardMarkup:
    """Asosiy menyu: ekran pastidagi doimiy tugmalar (tanlangan tilda).

    Handler'lar tugmalarni matn bo'yicha emas, bot.filters.MenuButton orqali taniydi.
    """

    def button(key: str) -> KeyboardButton:
        return KeyboardButton(text=t(lang, f"menu.{key}"))

    return ReplyKeyboardMarkup(
        keyboard=[
            [button("rates"), button("banks")],
            [button("convert")],                  # yolg'iz tugma: butun qatorni egallaydi
            [button("help"), button("language")],
        ],
        resize_keyboard=True,
        input_field_placeholder=t(lang, "menu.placeholder"),
    )


class LanguageChoice(CallbackData, prefix="lang"):
    """Til tugmasining yashirin ma'lumoti: "lang:uz_cyrl"."""

    code: str


def language_prompt() -> str:
    """Til so'rovi 4 tilda birga: foydalanuvchi qaysi tilni bilishi hali noma'lum."""
    return "\n".join(dict.fromkeys(translations("language.prompt").values()))


def language_menu() -> InlineKeyboardMarkup:
    """4 ta til tugmasi, har qatorda 2 ta; har biri o'z tilida yozilgan."""
    buttons = [
        InlineKeyboardButton(
            text=t(code, "language.name"),
            callback_data=LanguageChoice(code=code).pack(),
        )
        for code in LANGUAGES
    ]
    return InlineKeyboardMarkup(inline_keyboard=[buttons[:2], buttons[2:]])


class BankCurrency(CallbackData, prefix="bank"):
    """Bank kurslari xabaridagi valyuta tugmasi: "bank:EUR"."""

    code: str


SELECTED_MARK = "✓"   # tanlangan valyuta tugmasida


def bank_currency_menu(selected: str) -> InlineKeyboardMarkup:
    """[ 🇺🇸 USD ✓ ] [ 🇪🇺 EUR ] [ 🇷🇺 RUB ]: tanlangani belgilangan."""
    buttons = []
    for code in BANK_CURRENCIES:
        label = f"{CURRENCY_FLAGS[code]} {code}"
        if code == selected:
            label += f" {SELECTED_MARK}"
        buttons.append(
            InlineKeyboardButton(text=label, callback_data=BankCurrency(code=code).pack())
        )
    return InlineKeyboardMarkup(inline_keyboard=[buttons])


class OpenBanks(CallbackData, prefix="banks"):
    """Hisoblash javobidagi [🏦 Barcha banklar] tugmasi: "banks:USD" (12.3)."""

    code: str


def all_banks_button(code: str, lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    """Bitta tugma: shu valyuta bo'yicha banklar ro'yxati yangi xabarda ochiladi."""
    button = InlineKeyboardButton(
        text=t(lang, "convert.all_banks"), callback_data=OpenBanks(code=code).pack()
    )
    return InlineKeyboardMarkup(inline_keyboard=[[button]])


class AmountChoice(CallbackData, prefix="amt"):
    """Noaniq summa tugmasining yashirin ma'lumoti: "amt:100000.00:UZS:USD"."""

    amount: str       # Decimal matn ko'rinishida
    currency: str     # berilgan valyuta: "UZS", "USD", "EUR"
    target: str = ""  # so'ralgan valyuta ("necha dollar"); bo'sh: so'ralmagan


def amount_choice_menu(
    amount: Decimal, target: str | None = None, lang: str = DEFAULT_LANGUAGE
) -> InlineKeyboardMarkup:
    """Valyutasiz kichik son uchun tanlov: 100 000 so'm · 100 $ · 100 € · 100 so'm.

    So'ralgan valyutaning o'zi ro'yxatdan chiqariladi ("100 $ necha dollar" ma'nosiz).
    """
    amount = amount.quantize(Decimal("0.01"))
    options = [
        (amount * 1000, "UZS"),
        (amount, "USD"),
        (amount, "EUR"),
        (amount, "UZS"),
    ]
    buttons = [
        InlineKeyboardButton(
            text=f"{format_amount(value, lang)} {currency_sign(currency, lang)}",
            callback_data=AmountChoice(
                amount=str(value), currency=currency, target=target or ""
            ).pack(),
        )
        for value, currency in options
        if currency != target
    ]
    rows = [row for row in (buttons[:2], buttons[2:]) if row]  # bo'sh qator bo'lmasin
    return InlineKeyboardMarkup(inline_keyboard=rows)
