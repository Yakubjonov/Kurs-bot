"""Foydalanuvchi yozgan summani "o'qish" (parse qilish).

Misollar:
    parse_amount("100 000")                -> 100000, valyuta yozilmagan
    parse_amount("1,5 млн")                -> 1500000, valyuta yozilmagan
    parse_amount("100 $")                  -> 100, manba: USD
    parse_amount("100 ming necha dollar")  -> 100000, so'ralgan: USD
    parse_amount("100 dolar necha som")    -> 100, manba: USD, so'ralgan: UZS
    parse_amount("100 минг неча доллар")   -> 100000, so'ralgan: USD (kirill -> lotin)
    parse_amount("100 dollars in euros")   -> 100, manba: USD, so'ralgan: EUR

Ajratgich qoidasi: nuqta yoki verguldan keyin roppa-rosa 3 ta raqam kelsa,
bu ming ajratgich ("100.000" = 100 000), aks holda kasr ("1.5" = 1,5).

So'zlarni tanish tartibi (hammasi lotin yozuvida: "млн" -> "mln"):
    1. aniq moslik:            "mln", "necha"
    2. boshlanishi bo'yicha:   "dollarga", "долларов" (faqat valyutalar)
    3. imlo xatosi (rapidfuzz): "dolar", "mng", "thousnd" (birinchi harf mos bo'lishi shart)
"""

import re
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum

from rapidfuzz import fuzz, process

UZS, USD, EUR, RUB = "UZS", "USD", "EUR", "RUB"

MIN_AMOUNT = Decimal("0.01")
MAX_AMOUNT = Decimal(10) ** 12  # 1 000 000 000 000

# Imlo xatosini qidirish sozlamalari (tanlov sababi: docs/PLAN.md, 6-bosqich va 8.5;
# README'ning "Summa qanday o'qiladi" bo'limi).
# fuzz.ratio 0..100 ball beradi; shu balldan past o'xshashlik hisobga olinmaydi.
FUZZY_THRESHOLD = 80
FUZZY_MIN_INPUT = 3  # bundan qisqa so'zlarda imlo xatosi qidirilmaydi
FUZZY_MIN_WORD = 4   # lug'atning faqat shundan uzun so'zlari bilan solishtiriladi


class WordKind(Enum):
    CURRENCY = "currency"      # dollar, евро, so'm
    MULTIPLIER = "multiplier"  # ming, mln
    TARGET = "target"          # necha, qancha, сколько, в, to: keyingi valyuta so'ralgan
    FILLER = "filler"          # bo'ladi, qilsa, будет: e'tiborsiz qoldiriladi


@dataclass(frozen=True)
class Meaning:
    kind: WordKind
    currency: str | None = None
    multiplier: Decimal | None = None


_THOUSAND = Decimal(1_000)
_MILLION = Decimal(1_000_000)
_BILLION = Decimal(1_000_000_000)

# Taniladigan so'zlar. Kalitlar LOTIN yozuvida va apostrofsiz:
# "so'm" -> "som", "минг" -> "ming", "тысяч" -> "tysyach".
WORDS: dict[str, Meaning] = {
    # Savol so'zlari: keyingi valyuta so'ralgan ("necha dollar", "in euros")
    **dict.fromkeys(
        (
            "necha", "nechi", "qancha",          # o'zbekcha (kirillcha ham: "неча" -> "necha")
            "skolko", "v",                       # ruscha
            "to", "in", "how", "much", "many", "what",  # inglizcha
        ),
        Meaning(WordKind.TARGET),
    ),
    # E'tiborsiz qoldiriladigan so'zlar
    **dict.fromkeys(
        ("boladi", "qilsa", "budet", "is", "are", "convert"), Meaning(WordKind.FILLER)
    ),
    # Ko'paytuvchilar
    **dict.fromkeys(
        ("k", "ming", "tys", "tysyach", "tysyacha", "tysyachi", "thousand", "thousands"),
        Meaning(WordKind.MULTIPLIER, multiplier=_THOUSAND),
    ),
    **dict.fromkeys(
        ("mln", "million", "milliona", "millionov", "millions"),
        Meaning(WordKind.MULTIPLIER, multiplier=_MILLION),
    ),
    **dict.fromkeys(
        ("mlrd", "milliard", "billion", "billions"),
        Meaning(WordKind.MULTIPLIER, multiplier=_BILLION),
    ),
    # Valyutalar
    **dict.fromkeys(("dollar", "usd"), Meaning(WordKind.CURRENCY, currency=USD)),
    **dict.fromkeys(
        ("euro", "evro", "yevro", "eur"), Meaning(WordKind.CURRENCY, currency=EUR)
    ),
    **dict.fromkeys(
        ("rubl", "rub", "ruble", "rouble"), Meaning(WordKind.CURRENCY, currency=RUB)
    ),
    **dict.fromkeys(
        ("som", "sum", "uzs", "soum"), Meaning(WordKind.CURRENCY, currency=UZS)
    ),
}

# Valyuta so'zining boshlanishi: "dollarga", "долларов" (dollarov), "рублей" (rubley),
# "dollars", "euros", "roubles", "soums".
# RUB uchun "rub" emas, "rubl": aks holda "rubob" (cholg'u) ham rubl bo'lib qoladi.
CURRENCY_PREFIXES: dict[str, tuple[str, ...]] = {
    USD: ("dollar", "doll", "usd"),
    EUR: ("eur", "evro", "yevro"),
    RUB: ("rubl", "roubl"),
    UZS: ("som", "sum", "uzs", "soum"),
}

CURRENCY_SYMBOLS = {"$": USD, "€": EUR, "₽": RUB}

# Imlo xatosi qidirilganda shu qo'shimchalarsiz variant ham solishtiriladi
# ("dolarga" -> "dolar", "доларов" -> "dolar", "thousnds" -> "thousnd")
SUFFIXES = ("gacha", "dan", "ga", "ni", "da", "ov", "ey", "a", "i", "u", "s")

# Imlo xatosi uchun solishtiriladigan so'zlar: faqat yetarlicha uzunlari,
# birinchi harfi bo'yicha guruhlangan. Birinchi harf mos kelishi SHART: aks holda
# "trillion" -> "million", "billion" -> "million" bo'lib, summa 1000 marta xato chiqardi.
# Odamlar odatda so'z o'rtasida xato qiladi (dolar, thousnd, milion), boshida emas.
_FUZZY_WORDS = [word for word in WORDS if len(word) >= FUZZY_MIN_WORD]
_FUZZY_BY_LETTER: dict[str, list[str]] = {}
for _word in _FUZZY_WORDS:
    _FUZZY_BY_LETTER.setdefault(_word[0], []).append(_word)


class ErrorKind(Enum):
    """Summani o'qib bo'lmaganda xato turi."""

    NO_NUMBER = "no_number"                # son umuman yo'q ("abc")
    MANY_NUMBERS = "many_numbers"          # bir nechta son ("100, 200")
    BAD_NUMBER = "bad_number"              # son buzuq ("1.5.6")
    UNKNOWN_WORD = "unknown_word"          # notanish so'z ("100 olma")
    MANY_CURRENCIES = "many_currencies"    # "100 $ € ₽"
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
    currency: str | None        # berilgan valyuta; None, agar yozilmagan bo'lsa
    target: str | None = None   # so'ralgan valyuta ("necha dollar"); None, agar yo'q


# --- Matnni tayyorlash -------------------------------------------------------

_APOSTROPHES = str.maketrans({c: "'" for c in "‘’ʻʼ`´"})
_SPACES = re.compile(r"\s+")
_TOKENS = re.compile(
    r"(?P<number>(?P<minus>[-−–] ?)?(?P<digits>\d+(?:[ .,]\d+)*))"
    r"|(?P<word>[^\W\d_]+(?:'[^\W\d_]+)*)"
    r"|(?P<symbol>[$€₽])"
)
_TO_LATIN = str.maketrans({
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo",
    "ж": "j", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
    "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "x", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sh", "ъ": "",
    "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
    "ў": "o", "қ": "q", "ғ": "g", "ҳ": "h",
    "'": "",
})


def to_latin(word: str) -> str:
    """Kirill harflarini lotinga o'giradi, apostrofni olib tashlaydi: 'сўм' -> 'som'."""
    return word.lower().translate(_TO_LATIN)


# --- So'zni tanish -----------------------------------------------------------

def _fuzzy_match(word: str) -> str | None:
    """Imlo xatosi bo'lgan so'zga eng o'xshash lug'at so'zini topadi."""
    candidates = [word] + [
        word[: -len(suffix)]
        for suffix in SUFFIXES
        if word.endswith(suffix) and len(word) - len(suffix) >= FUZZY_MIN_INPUT
    ]
    best: tuple[str, float] | None = None
    for candidate in candidates:
        if len(candidate) < FUZZY_MIN_INPUT:
            continue
        found = process.extractOne(
            candidate,
            _FUZZY_BY_LETTER.get(candidate[0], []),
            scorer=fuzz.ratio,
            score_cutoff=FUZZY_THRESHOLD,
        )
        if found and (best is None or found[1] > best[1]):
            best = (found[0], found[1])
    return best[0] if best else None


def classify_word(word: str) -> Meaning | None:
    """So'zning ma'nosini aniqlaydi. Tanimasa, None qaytaradi."""
    latin = to_latin(word)

    if latin in WORDS:
        return WORDS[latin]

    for code, prefixes in CURRENCY_PREFIXES.items():
        if latin.startswith(prefixes):
            return Meaning(WordKind.CURRENCY, currency=code)

    match = _fuzzy_match(latin)
    return WORDS[match] if match else None


# --- Son -------------------------------------------------------------------------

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


# --- Valyutalar --------------------------------------------------------------

def _unique(items: list[str]) -> list[str]:
    return list(dict.fromkeys(items))


@dataclass(frozen=True)
class _Mention:
    """Matnda uchragan valyuta."""

    currency: str
    asked: bool   # savol so'zidan keyin keldi: "necha dollar"
    has_ga: bool  # "-ga" qo'shimchasi bor: "so'mga"


def _resolve_currencies(mentions: list[_Mention]) -> tuple[str | None, str | None]:
    """Yozilgan valyutalardan (manba, so'ralgan) juftini aniqlaydi."""
    if any(m.asked for m in mentions):
        # "100 dollar necha so'm": savol so'zidan keyingisi so'ralgan
        sources = _unique([m.currency for m in mentions if not m.asked])
        targets = _unique([m.currency for m in mentions if m.asked])
    else:
        # "100 dollarni so'mga": "-ga" qo'shimchalisi so'ralgan
        sources = _unique([m.currency for m in mentions if not m.has_ga])
        targets = _unique([m.currency for m in mentions if m.has_ga])
        if not sources:
            # "100 dollarga" yolg'iz: bu "100 dollar evaziga", ya'ni manba
            sources, targets = targets, []
        if not targets and len(sources) == 2:
            # "100 dollar so'm": birinchisi manba, ikkinchisi so'ralgan
            sources, targets = sources[:1], sources[1:]

    if len(sources) > 1 or len(targets) > 1:
        raise ParseError(ErrorKind.MANY_CURRENCIES)

    source = sources[0] if sources else None
    target = targets[0] if targets else None
    if target == source:
        target = None
    return source, target


# --- Asosiy funksiya ---------------------------------------------------------

def parse_amount(text: str) -> ParsedAmount:
    """Matndan summa, valyuta va so'ralgan valyutani topadi.

    Xato bo'lsa, ParseError chiqadi.
    """
    normalized = _SPACES.sub(" ", text.translate(_APOSTROPHES)).strip().lower()

    numbers: list[re.Match[str]] = []
    mentions: list[_Mention] = []
    multipliers: list[Decimal] = []
    unknown: list[str] = []
    asking = False    # sondan keyin savol so'zi ("necha", "в", "in") uchradimi
    question = False  # umuman savol so'zi uchradimi (sondan oldin ham)

    for token in _TOKENS.finditer(normalized):
        if token["number"]:
            numbers.append(token)
            continue

        if token["symbol"]:
            mentions.append(_Mention(CURRENCY_SYMBOLS[token["symbol"]], asking, False))
            continue

        word = token["word"]
        meaning = classify_word(word)
        if meaning is None:
            unknown.append(word)
        elif meaning.kind is WordKind.TARGET:
            # "сколько будет 100 долларов": sondan oldingi savol so'zi sondan
            # keyingi valyutani so'ralgan qilmaydi (u manba)
            asking = asking or bool(numbers)
            question = True
        elif meaning.kind is WordKind.MULTIPLIER:
            multipliers.append(meaning.multiplier)
        elif meaning.kind is WordKind.CURRENCY:
            has_ga = to_latin(word).endswith("ga")
            # "how many dollars is 100 thousand": savol so'zidan keyin, sondan
            # OLDIN kelgan valyuta ham so'ralgan
            asked = asking or (question and not numbers)
            mentions.append(_Mention(meaning.currency, asked, has_ga))
        # WordKind.FILLER: e'tiborsiz qoldiramiz

    if not numbers:
        raise ParseError(ErrorKind.NO_NUMBER)
    if len(numbers) > 1:
        raise ParseError(ErrorKind.MANY_NUMBERS)
    if unknown:
        raise ParseError(ErrorKind.UNKNOWN_WORD, unknown[0])
    if len(multipliers) > 1:
        raise ParseError(ErrorKind.MANY_MULTIPLIERS)
    source, target = _resolve_currencies(mentions)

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

    return ParsedAmount(amount=amount, currency=source, target=target)
