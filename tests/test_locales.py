"""locales/ til fayllari va bot/i18n.py uchun testlar."""

import re
import shutil
from pathlib import Path

import pytest

from bot.utils.parser import parse_amount
from bot.i18n import (
    DEFAULT_LANGUAGE,
    LANGUAGES,
    LOCALES_DIR,
    LocaleError,
    load_locales,
    placeholders,
    t,
    translations,
)

TEXTS = load_locales()
BASE_KEYS = set(TEXTS[DEFAULT_LANGUAGE])
MENU_KEYS = ["menu.rates", "menu.banks", "menu.convert", "menu.help", "menu.language"]


# --- Haqiqiy fayllar ---------------------------------------------------------

def test_all_four_languages_are_loaded() -> None:
    assert set(TEXTS) == set(LANGUAGES) == {"uz_latn", "uz_cyrl", "ru", "en"}


@pytest.mark.parametrize("lang", LANGUAGES)
def test_same_keys_in_every_language(lang: str) -> None:
    keys = set(TEXTS[lang])
    assert keys - BASE_KEYS == set(), "ortiqcha kalitlar"
    assert BASE_KEYS - keys == set(), "yetishmayotgan kalitlar"


@pytest.mark.parametrize("lang", LANGUAGES)
def test_same_placeholders_in_every_language(lang: str) -> None:
    for key in BASE_KEYS:
        if key.startswith("format."):
            continue  # sana ko'rinishi tillarda ataylab har xil
        base = placeholders(TEXTS[DEFAULT_LANGUAGE][key])
        assert placeholders(TEXTS[lang][key]) == base, key


@pytest.mark.parametrize("lang", LANGUAGES)
def test_no_empty_texts(lang: str) -> None:
    for key, text in TEXTS[lang].items():
        assert text, key
        if not key.startswith("format."):  # ming ajratgich " " bo'lishi mumkin
            assert text.strip(), key


@pytest.mark.parametrize("lang", LANGUAGES)
def test_menu_buttons_are_distinct_within_language(lang: str) -> None:
    labels = [TEXTS[lang][key] for key in MENU_KEYS]
    assert len(set(labels)) == len(labels)


def test_menu_button_text_never_means_two_different_things() -> None:
    """Bir xil tugma matni ikki xil vazifani bildirmasligi kerak (masalan, "ℹ️ Help")."""
    owner: dict[str, str] = {}
    for key in MENU_KEYS:
        for text in translations(key).values():
            assert owner.setdefault(text, key) == key, f"{text!r}: {owner[text]} va {key}"


def test_language_names_are_distinct() -> None:
    names = translations("language.name")
    assert len(set(names.values())) == 4


def test_uzbek_cyrillic_uses_uzbek_letters_not_russian() -> None:
    """uz_cyrl tasodifan ruscha yozilmagan: ў қ ҳ bor, ы щ yo'q.

    (ғ hozirgi matnlarda uchramaydi: unga muhtoj so'z yo'q.)
    """
    text = " ".join(TEXTS["uz_cyrl"].values()).lower()
    for letter in "ўқҳ":
        assert letter in text, f"'{letter}' harfi ishlatilmagan"
    for letter in "ыщ":
        assert letter not in text, f"ruscha '{letter}' harfi bor"


def test_every_text_can_be_formatted() -> None:
    """Har bir matn o'z o'zgaruvchilari bilan xatosiz to'ldiriladi."""
    for lang in LANGUAGES:
        for key, text in TEXTS[lang].items():
            params = {name: 1 for name in placeholders(text)}
            t(lang, key, **params)


@pytest.mark.parametrize("lang", LANGUAGES)
def test_every_example_in_texts_is_understood(lang: str) -> None:
    """Matnlardagi <code>namuna</code> larni bot o'zi tushunishi shart:
    foydalanuvchi ularni ko'chirib yuboradi."""
    examples = [
        example
        for key, text in TEXTS[lang].items()
        for example in re.findall(r"<code>(.*?)</code>", text)
        if not example.startswith("/")  # buyruqlar summa emas
    ]
    assert examples, "namunalar topilmadi"
    for example in examples:
        parse_amount(example)  # ParseError chiqsa, test yiqiladi va namunani ko'rsatadi


# --- t() va translations() ----------------------------------------------------

def test_t_fills_placeholders() -> None:
    assert t("uz_latn", "language.changed", name="X") == "✅ Til tanlandi: X"
    assert t("ru", "menu.rates") == "💵 Курсы"


def test_t_unknown_key_raises() -> None:
    with pytest.raises(KeyError):
        t("en", "no.such.key")


def test_t_missing_param_raises() -> None:
    with pytest.raises(KeyError):
        t("en", "language.changed")


def test_translations_returns_all_languages() -> None:
    assert translations("menu.help") == {
        "uz_latn": "ℹ️ Yordam",
        "uz_cyrl": "ℹ️ Ёрдам",
        "ru": "ℹ️ Помощь",
        "en": "ℹ️ Help",
    }


# --- load_locales() buzilgan fayllarni topadimi --------------------------------

@pytest.fixture
def locales_copy(tmp_path: Path) -> Path:
    """Haqiqiy til fayllarining nusxasi: testlar shu nusxani buzadi."""
    copy = tmp_path / "locales"
    shutil.copytree(LOCALES_DIR, copy)
    return copy


def _edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def test_detects_missing_key(locales_copy: Path) -> None:
    _edit(locales_copy / "ru.toml", 'zero = "Сумма должна быть больше 0."\n', "")
    with pytest.raises(LocaleError, match=r"ru: 'convert.errors.zero' kaliti yo'q"):
        load_locales(locales_copy)


def test_detects_extra_key(locales_copy: Path) -> None:
    _edit(locales_copy / "en.toml", "[menu]\n", '[menu]\nextra = "x"\n')
    with pytest.raises(LocaleError, match=r"en: ortiqcha kalit 'menu.extra'"):
        load_locales(locales_copy)


def test_detects_wrong_placeholder(locales_copy: Path) -> None:
    _edit(locales_copy / "uz_cyrl.toml", "{name}! 👋", "{ism}! 👋")
    with pytest.raises(LocaleError, match=r"uz_cyrl: 'start.greeting' o'zgaruvchilari"):
        load_locales(locales_copy)


def test_detects_empty_text(locales_copy: Path) -> None:
    _edit(locales_copy / "en.toml", 'help = "Help"', 'help = "  "')
    with pytest.raises(LocaleError, match=r"en: 'commands.help' bo'sh"):
        load_locales(locales_copy)


def test_detects_broken_toml(locales_copy: Path) -> None:
    _edit(locales_copy / "ru.toml", 'rates = "💵 Курсы"', 'rates = "💵 Курсы')
    with pytest.raises(LocaleError, match=r"ru.toml: TOML xatosi"):
        load_locales(locales_copy)


def test_detects_missing_file(locales_copy: Path) -> None:
    (locales_copy / "en.toml").unlink()
    with pytest.raises(LocaleError, match=r"en.toml: fayl topilmadi"):
        load_locales(locales_copy)
