"""bot/utils/parser.py uchun testlar.

Ishga tushirish:  pytest
"""

from decimal import Decimal

import pytest

from bot.utils.parser import (
    EUR,
    FUZZY_THRESHOLD,
    RUB,
    USD,
    UZS,
    ErrorKind,
    ParseError,
    classify_word,
    parse_amount,
)


# --- Son formatlari ----------------------------------------------------------

@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # Talab qilingan formatlar
        ("100000", "100000"),
        ("100 000", "100000"),
        ("100.000", "100000"),
        ("100,000", "100000"),
        ("100 ming", "100000"),
        ("100 минг", "100000"),
        ("100 тыс", "100000"),
        ("100k", "100000"),
        ("1 mln", "1000000"),
        ("1.5 mln", "1500000"),
        ("1,5 млн", "1500000"),
        # Ko'paytuvchining boshqa ko'rinishlari
        ("100 тыс.", "100000"),
        ("100К", "100000"),
        ("100ming", "100000"),
        ("2 mlrd", "2000000000"),
        ("1.5k", "1500"),
        # Ajratgich qoidasi: nuqta/verguldan keyin 3 ta raqam = ming ajratgich
        ("1.234", "1234"),
        ("1,234", "1234"),
        ("1.000.000", "1000000"),
        ("1 000 000", "1000000"),
        # ... aks holda kasr
        ("12.5", "12.5"),
        ("0,5", "0.5"),
        ("1.23", "1.23"),
        ("1.2345", "1.2345"),
        # Ming ajratgich + kasr birga
        ("1,000.50", "1000.50"),
        ("1.000,5", "1000.5"),
        ("1 000,5", "1000.5"),
        # Bo'sh joylar va katta-kichik harflar
        ("  100 000  ", "100000"),
        ("100 000", "100000"),  # bo'linmas bo'sh joy (nusxalanganda uchraydi)
        ("100 MING", "100000"),
        # Chegara: aynan eng katta ruxsat etilgan summa
        ("1 000 000 000 000", "1000000000000"),
    ],
)
def test_number_formats(text: str, expected: str) -> None:
    result = parse_amount(text)
    assert result.amount == Decimal(expected)
    assert result.currency is None


# --- Valyutalar --------------------------------------------------------------

@pytest.mark.parametrize(
    ("text", "amount", "currency"),
    [
        # USD
        ("100 $", "100", USD),
        ("$100", "100", USD),
        ("100$", "100", USD),
        ("100 dollar", "100", USD),
        ("100 dollarga", "100", USD),
        ("100 USD", "100", USD),
        ("100 долл", "100", USD),
        ("100 долларов", "100", USD),
        # EUR
        ("50 eur", "50", EUR),
        ("50€", "50", EUR),
        ("€ 50", "50", EUR),
        ("50 euro", "50", EUR),
        ("50 yevro", "50", EUR),
        ("50 евро", "50", EUR),
        # RUB
        ("1000 rubl", "1000", RUB),
        ("1000 руб", "1000", RUB),
        ("1000 рублей", "1000", RUB),
        ("1000 рубль", "1000", RUB),  # o'zbek kirill: ь bilan
        ("1000 рубл", "1000", RUB),   # ь siz ham
        ("1000₽", "1000", RUB),
        # So'm aniq yozilgan
        ("100 000 so'm", "100000", UZS),
        ("100 000 so‘m", "100000", UZS),
        ("100 000 soʻm", "100000", UZS),
        ("100 сум", "100", UZS),
        ("100 UZS", "100", UZS),
        # Ko'paytuvchi + valyuta
        ("2 ming $", "2000", USD),
        ("1,5 млн so'm", "1500000", UZS),
        ("1.5k евро", "1500", EUR),
        # Bir xil valyuta ikki marta yozilsa, xato emas
        ("$100 usd", "100", USD),
    ],
)
def test_currencies(text: str, amount: str, currency: str) -> None:
    result = parse_amount(text)
    assert result.amount == Decimal(amount)
    assert result.currency == currency


# --- Noto'g'ri kiritishlar ---------------------------------------------------

@pytest.mark.parametrize(
    ("text", "kind"),
    [
        ("abc", ErrorKind.NO_NUMBER),
        ("", ErrorKind.NO_NUMBER),
        ("   ", ErrorKind.NO_NUMBER),
        ("dollar", ErrorKind.NO_NUMBER),
        ("-5", ErrorKind.NEGATIVE),
        ("- 5", ErrorKind.NEGATIVE),
        ("−5 $", ErrorKind.NEGATIVE),
        ("0", ErrorKind.ZERO),
        ("0,00", ErrorKind.ZERO),
        ("0 $", ErrorKind.ZERO),
        ("0,0001", ErrorKind.TOO_SMALL),
        ("10000000000000", ErrorKind.TOO_LARGE),
        ("1 000 000 000 001", ErrorKind.TOO_LARGE),
        ("999999999999999999999999999999", ErrorKind.TOO_LARGE),
        ("5000 mlrd", ErrorKind.TOO_LARGE),
        ("100, 200", ErrorKind.MANY_NUMBERS),
        ("100 va 200", ErrorKind.MANY_NUMBERS),
        ("100 olma", ErrorKind.UNKNOWN_WORD),
        ("100 $ € ₽", ErrorKind.MANY_CURRENCIES),
        ("100 $ € necha so'm", ErrorKind.MANY_CURRENCIES),
        ("100 so'm necha dollar yoki evro", ErrorKind.UNKNOWN_WORD),
        ("100 so'm necha dollar evro", ErrorKind.MANY_CURRENCIES),
        ("100 ming mln", ErrorKind.MANY_MULTIPLIERS),
        ("1.5.6", ErrorKind.BAD_NUMBER),
        ("1 5", ErrorKind.BAD_NUMBER),
        ("1000.000", ErrorKind.BAD_NUMBER),
        ("1.000,000", ErrorKind.BAD_NUMBER),
        ("1.000.5", ErrorKind.BAD_NUMBER),
    ],
)
def test_invalid_input(text: str, kind: ErrorKind) -> None:
    with pytest.raises(ParseError) as error:
        parse_amount(text)
    assert error.value.kind == kind


def test_unknown_word_is_reported() -> None:
    with pytest.raises(ParseError) as error:
        parse_amount("100 olma")
    assert error.value.detail == "olma"


# --- Ortiqcha so'zlar va so'ralgan valyuta -----------------------------------

@pytest.mark.parametrize(
    ("text", "amount", "currency", "target"),
    [
        # Foydalanuvchi bergan misollar
        ("100 ming necha dollar", "100000", None, USD),
        ("100 dollar necha so'm", "100", USD, UZS),
        ("100 dolar necha som", "100", USD, UZS),
        ("1,5 mln qancha evro", "1500000", None, EUR),
        # Ortiqcha so'zlar va "?" e'tiborsiz qoldiriladi
        ("100 ming necha dollar bo'ladi?", "100000", None, USD),
        ("100 ming so'm necha dollar boladi", "100000", UZS, USD),
        ("100 dollar qilsa necha sum", "100", USD, UZS),
        ("100 ming necha", "100000", None, None),
        ("qancha bo'ladi 100 $", "100", USD, None),
        ("сколько будет 100 долларов в рублях", "100", USD, RUB),
        ("100 долл сколько евро", "100", USD, EUR),
        ("100 000 сум", "100000", UZS, None),
        # Valyutadan valyutaga
        ("100 dollar necha evro", "100", USD, EUR),
        ("100 $ to eur", "100", USD, EUR),
        # Savol so'zisiz ikki valyuta: birinchisi manba, ikkinchisi so'ralgan
        ("100 dollar so'm", "100", USD, UZS),
        ("100 dollar евро", "100", USD, EUR),
        ("100 $ €", "100", USD, EUR),
        # "-ga" qo'shimchasi
        ("100 dollarni so'mga", "100", USD, UZS),
        ("100 dolarga necha so'm", "100", USD, UZS),
        ("100 dollarga", "100", USD, None),  # yolg'iz: "100 dollar evaziga"
        # So'ralgan valyuta berilgani bilan bir xil bo'lsa, e'tiborsiz
        ("100 dollar necha dollar", "100", USD, None),
    ],
)
def test_target_currency(
    text: str, amount: str, currency: str | None, target: str | None
) -> None:
    result = parse_amount(text)
    assert result.amount == Decimal(amount)
    assert result.currency == currency
    assert result.target == target


# --- Imlo xatolari -----------------------------------------------------------

@pytest.mark.parametrize(
    ("text", "amount", "currency"),
    [
        ("100 dolar", "100", USD),
        ("100 dollr", "100", USD),
        ("100 dollor", "100", USD),
        ("100 doller", "100", USD),
        ("100 dolr", "100", USD),       # aynan chegarada: 80 ball
        ("100 долар", "100", USD),
        ("100 доларов", "100", USD),
        ("50 evro", "50", EUR),
        ("50 yevro", "50", EUR),
        ("50 yevroo", "50", EUR),
        ("100 rubil", "100", RUB),
        ("100 mng", "100000", None),
        ("100 mingg", "100000", None),
        ("100 mingta", "100000", None),
        ("1 mlн", "1000000", None),     # aralash yozuv: lotin "ml" + kirill "н"
        ("2 milion", "2000000", None),
        ("2 millon", "2000000", None),
        ("3 tisyach", "3000", None),
    ],
)
def test_typos_are_recognized(text: str, amount: str, currency: str | None) -> None:
    result = parse_amount(text)
    assert result.amount == Decimal(amount)
    assert result.currency == currency


@pytest.mark.parametrize(
    ("text", "target"),
    [
        ("100 ming qacha dolar", USD),
        ("100 ming nech dollar", USD),
        ("100 dollar necha so'm buladi", UZS),
    ],
)
def test_typos_in_question_words(text: str, target: str) -> None:
    assert parse_amount(text).target == target


@pytest.mark.parametrize(
    "word",
    [
        "milliy",   # 76,9 ball "million" bilan: tanilsa, summa million marta oshardi
        "bolalar",  # 76,9 ball "dollar" bilan
        "molar",    # 72,7 ball "dollar" bilan
        "olma",
        "salom",
        "rubob",    # "rub" prefiksi bo'lganda rubl bo'lib qolardi
        "ewro",     # 75 ball: chegaradan past (ataylab)
        "dala",
        "minus",
    ],
)
def test_similar_words_are_not_overmatched(word: str) -> None:
    assert classify_word(word) is None
    with pytest.raises(ParseError) as error:
        parse_amount(f"100 {word}")
    assert error.value.kind == ErrorKind.UNKNOWN_WORD


def test_fuzzy_threshold_value() -> None:
    """Chegara o'zgarsa, yuqoridagi chegaraviy testlarni qayta ko'rib chiqish kerak."""
    assert FUZZY_THRESHOLD == 80
