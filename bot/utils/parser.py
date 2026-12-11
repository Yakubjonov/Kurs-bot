"""Foydalanuvchi yozgan summani "o'qish" (parse qilish).

Misollar:
    parse_amount("100 000")  -> 100000, valyuta yozilmagan
    parse_amount("1,5 млн")  -> 1500000, valyuta yozilmagan
    parse_amount("100 $")    -> 100, USD
    parse_amount("50 евро")  -> 50, EUR

Ajratgich qoidasi: nuqta yoki verguldan keyin roppa-rosa 3 ta raqam kelsa,
bu ming ajratgich ("100.000" = 100 000), aks holda kasr ("1.5" = 1,5).
"""

import re
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum

UZS, USD, EUR, RUB = "UZS", "USD", "EUR", "RUB"

MIN_AMOUNT = Decimal("0.01")
MAX_AMOUNT = Decimal(10) ** 12  # 1 000 000 000 000

# Valyuta so'zlari. So'z shulardan biri bilan BOSHLANSA, valyuta tanib olinadi:
# "dollar" -> "dollarga", "dollari"; "руб" -> "рубль", "рублей".
CURRENCY_WORDS: dict[str, tuple[str, ...]] = {
    USD: ("dollar", "usd", "долл"),
    EUR: ("eur", "yevro", "evro", "евро"),
    RUB: ("rubl", "rub", "руб"),
    UZS: ("so'm", "som", "uzs", "сум", "сўм"),
}

CURRENCY_SYMBOLS = {"$": USD, "€": EUR, "₽": RUB}

# Ko'paytuvchi so'zlar (aniq mos kelishi kerak)
_THOUSAND = Decimal(1_000)
_MILLION = Decimal(1_000_000)
_BILLION = Decimal(1_000_000_000)
MULTIPLIERS: dict[str, Decimal] = {
    **dict.fromkeys(
        ("k", "к", "ming", "минг", "тыс", "тысяч", "тысяча", "тысячи"), _THOUSAND
    ),
    **dict.fromkeys(
        ("mln", "млн", "million", "миллион", "миллиона", "миллионов"), _MILLION
    ),
    **dict.fromkeys(("mlrd", "млрд", "milliard", "миллиард"), _BILLION),
}


class ErrorKind(Enum):
    """Summani o'qib bo'lmaganda xato turi."""

    NO_NUMBER = "no_number"                # son umuman yo'q ("abc")
    MANY_NUMBERS = "many_numbers"          # bir nechta son ("100, 200")
    BAD_NUMBER = "bad_number"              # son buzuq ("1.5.6")
    UNKNOWN_WORD = "unknown_word"          # notanish so'z ("100 olma")
    MANY_CURRENCIES = "many_currencies"    # bir nechta valyuta ("100 $ €")
    MANY_MULTIPLIERS = "many_multipliers"  # "100 ming mln"
    NEGATIVE = "negative"                  # "-5"
    ZERO = "zero"                          # "0"
    TOO_SMALL = "too_small"                # 0,01 dan kichik
    TOO_LARGE = "too_large"                # MAX_AMOUNT dan katta


class ParseError(ValueError):
    """Summani o'qib bo'lmadi. `kind` xato turini, `detail` tafsilotni bildiradi."""

    def __init__(self, kind: ErrorKind, detail: str | None = None) -> None:
        super().__init__(kind.value if detail is None else f"{kind.value}: {detail}")
        self.kind = kind
        self.detail = detail


@dataclass(frozen=True)
class ParsedAmount:
    """O'qilgan summa."""

    amount: Decimal
    currency: str | None  # "UZS", "USD", "EUR", "RUB" yoki None (yozilmagan)


_APOSTROPHES = str.maketrans({c: "'" for c in "‘’ʻʼ`´"})
_SPACES = re.compile(r"\s+")
_TOKENS = re.compile(
    r"(?P<number>(?P<minus>[-−–] ?)?(?P<digits>\d+(?:[ .,]\d+)*))"
    r"|(?P<word>[^\W\d_]+(?:'[^\W\d_]+)*)"
    r"|(?P<symbol>[$€₽])"
)


def _currency_of(word: str) -> str | None:
    for code, prefixes in CURRENCY_WORDS.items():
        if word.startswith(prefixes):
            return code
    return None


def _parse_number(raw: str) -> Decimal:
    """'1 000 000', '1.000,5', '1,5' kabi sonni Decimal'ga aylantiradi."""
    parts = re.split(r"([ .,])", raw)  # "1.000,5" -> ["1", ".", "000", ",", "5"]
    groups, separators = parts[0::2], parts[1::2]

    # Oxirgi nuqta/verguldan keyin 3 ta raqam BO'LMASA, bu kasr qismi
    fraction = ""
    decimal_sep = None
    if separators and separators[-1] in ".," and len(groups[-1]) != 3:
        decimal_sep = separators.pop()
        fraction = groups.pop()

    # Qolgan ajratgichlar ming ajratgich: har biridan keyin roppa-rosa 3 ta raqam
    if separators:
        punctuation = {sep for sep in separators if sep != " "}
        if (
            not 1 <= len(groups[0]) <= 3
            or any(len(group) != 3 for group in groups[1:])
            or len(punctuation) > 1
            or decimal_sep in punctuation
        ):
            raise ParseError(ErrorKind.BAD_NUMBER, raw)

    integer = "".join(groups)
    return Decimal(f"{integer}.{fraction}" if fraction else integer)


def parse_amount(text: str) -> ParsedAmount:
    """Matndan summa va valyutani topadi. Xato bo'lsa, ParseError chiqadi."""
    normalized = _SPACES.sub(" ", text.translate(_APOSTROPHES)).strip().lower()

    numbers: list[re.Match[str]] = []
    currencies: set[str] = set()
    multipliers: list[Decimal] = []
    unknown: list[str] = []

    for token in _TOKENS.finditer(normalized):
        if token["number"]:
            numbers.append(token)
        elif token["symbol"]:
            currencies.add(CURRENCY_SYMBOLS[token["symbol"]])
        elif (word := token["word"]) in MULTIPLIERS:
            multipliers.append(MULTIPLIERS[word])
        elif code := _currency_of(word):
            currencies.add(code)
        else:
            unknown.append(word)

    if not numbers:
        raise ParseError(ErrorKind.NO_NUMBER)
    if len(numbers) > 1:
        raise ParseError(ErrorKind.MANY_NUMBERS)
    if unknown:
        raise ParseError(ErrorKind.UNKNOWN_WORD, unknown[0])
    if len(currencies) > 1:
        raise ParseError(ErrorKind.MANY_CURRENCIES)
    if len(multipliers) > 1:
        raise ParseError(ErrorKind.MANY_MULTIPLIERS)

    number = numbers[0]
    amount = _parse_number(number["digits"])
    if multipliers:
        amount *= multipliers[0]

    if amount == 0:
        raise ParseError(ErrorKind.ZERO)
    if number["minus"]:
        raise ParseError(ErrorKind.NEGATIVE)
    if amount < MIN_AMOUNT:
        raise ParseError(ErrorKind.TOO_SMALL)
    if amount > MAX_AMOUNT:
        raise ParseError(ErrorKind.TOO_LARGE)

    return ParsedAmount(amount=amount, currency=currencies.pop() if currencies else None)
