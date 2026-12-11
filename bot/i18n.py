"""Tarjimalar: locales/ papkasidagi TOML fayllardan matn olish.

Ishlatish:
    t("ru", "menu.rates")                      -> "💵 Курсы"
    t("uz_latn", "language.changed", name=...) -> "✅ Til tanlandi: ..."

Fayllar modul import qilinganda bir marta yuklanadi va tekshiriladi:
biror tilda kalit yoki o'zgaruvchi yetishmasa, bot ishga tushmaydi.
"""

import tomllib
from pathlib import Path
from string import Formatter

from bot.config import BASE_DIR

LANGUAGES = ("uz_latn", "uz_cyrl", "ru", "en")
DEFAULT_LANGUAGE = "uz_latn"
LOCALES_DIR = BASE_DIR / "locales"

# [format] bo'limi alohida qoidalarga ega:
# - o'zgaruvchilar tillarda ataylab har xil ("{day}.{month}.{year}" va "{month_name} {day}");
# - qiymat bo'sh joy bo'lishi mumkin (ming ajratgich " ").
_FREE_PLACEHOLDER_PREFIXES = ("format.",)


class LocaleError(Exception):
    """Til fayllarida xato bor."""


def _flatten(table: dict, prefix: str = "") -> dict[str, object]:
    """{"menu": {"rates": "..."}} -> {"menu.rates": "..."}."""
    flat: dict[str, object] = {}
    for key, value in table.items():
        full_key = f"{prefix}{key}"
        if isinstance(value, dict):
            flat.update(_flatten(value, f"{full_key}."))
        else:
            flat[full_key] = value
    return flat


def placeholders(text: str) -> set[str]:
    """Matndagi o'zgaruvchilar nomlari: "Salom, {name}!" -> {"name"}."""
    return {field for _, field, _, _ in Formatter().parse(text) if field}


def load_locales(directory: Path = LOCALES_DIR) -> dict[str, dict[str, str]]:
    """Barcha til fayllarini o'qiydi va tekshiradi. Xato bo'lsa, LocaleError."""
    texts: dict[str, dict[str, str]] = {}
    problems: list[str] = []

    for lang in LANGUAGES:
        path = directory / f"{lang}.toml"
        try:
            with path.open("rb") as file:
                flat = _flatten(tomllib.load(file))
        except FileNotFoundError:
            problems.append(f"{path.name}: fayl topilmadi")
            continue
        except tomllib.TOMLDecodeError as error:
            problems.append(f"{path.name}: TOML xatosi: {error}")
            continue

        for key, value in flat.items():
            if not isinstance(value, str):
                problems.append(f"{lang}: '{key}' matn emas")
            elif not value or (
                # ming ajratgich ataylab " " bo'lishi mumkin
                not value.strip() and not key.startswith(_FREE_PLACEHOLDER_PREFIXES)
            ):
                problems.append(f"{lang}: '{key}' bo'sh")
        texts[lang] = {key: value for key, value in flat.items() if isinstance(value, str)}

    base = texts.get(DEFAULT_LANGUAGE)
    if base is not None:
        for lang, lang_texts in texts.items():
            if lang == DEFAULT_LANGUAGE:
                continue
            for key in sorted(base.keys() - lang_texts.keys()):
                problems.append(f"{lang}: '{key}' kaliti yo'q")
            for key in sorted(lang_texts.keys() - base.keys()):
                problems.append(f"{lang}: ortiqcha kalit '{key}'")
            for key in sorted(base.keys() & lang_texts.keys()):
                if key.startswith(_FREE_PLACEHOLDER_PREFIXES):
                    continue
                expected, got = placeholders(base[key]), placeholders(lang_texts[key])
                if expected != got:
                    problems.append(
                        f"{lang}: '{key}' o'zgaruvchilari {sorted(got)}, "
                        f"kerak: {sorted(expected)}"
                    )

    if problems:
        raise LocaleError("Til fayllarida xato:\n  " + "\n  ".join(problems))
    return texts


_TEXTS = load_locales()


def t(lang: str, key: str, **params: object) -> str:
    """Kalit bo'yicha matn; {o'zgaruvchilar} params bilan to'ldiriladi."""
    return _TEXTS[lang][key].format(**params)


def guess_language(telegram_code: str | None) -> str:
    """Telegram ilovasi tilidan taxmin: "ru" -> ru, "en-US" -> en, boshqasi -> uz_latn.

    Telegram lotin va kirill o'zbekchani ajratmaydi ("uz"), shuning uchun lotin olinadi.
    """
    code = (telegram_code or "").lower()
    if code.startswith("ru"):
        return "ru"
    if code.startswith("en"):
        return "en"
    return DEFAULT_LANGUAGE


def translations(key: str) -> dict[str, str]:
    """Bitta kalitning barcha tillardagi matni: {"uz_latn": ..., "ru": ...}."""
    return {lang: _TEXTS[lang][key] for lang in LANGUAGES}
