"""bot/utils/unrecognized.py uchun testlar."""

import re
from collections.abc import Iterator
from pathlib import Path

import pytest

from bot.utils.unrecognized import (
    close_unrecognized_log,
    log_unrecognized,
    setup_unrecognized_log,
)

LINE = re.compile(
    r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} \| (?P<reason>\w+) \| (?P<lang>\w+) \| (?P<text>.*)"
)


@pytest.fixture
def log_path(tmp_path: Path) -> Iterator[Path]:
    """Vaqtinchalik log fayli; test tugagach yopiladi."""
    path = tmp_path / "logs" / "unrecognized.log"
    setup_unrecognized_log(path)
    yield path
    close_unrecognized_log()


def test_creates_folder_and_writes_time_reason_language_text(log_path: Path) -> None:
    log_unrecognized("100 olma", "unknown_word", "uz_cyrl")

    lines = log_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    match = LINE.fullmatch(lines[0])
    assert match, lines[0]
    assert match["reason"] == "unknown_word"
    assert match["lang"] == "uz_cyrl"
    assert match["text"] == "100 olma"


def test_each_message_is_one_line(log_path: Path) -> None:
    log_unrecognized("salom\nqalaysan", "no_number", "uz_latn")
    log_unrecognized("abc", "no_number", "en")

    lines = log_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert lines[0].endswith("| no_number | uz_latn | salom ⏎ qalaysan")


def test_non_latin_text_is_saved(log_path: Path) -> None:
    log_unrecognized("сто баксов 💵", "no_number", "ru")
    assert "сто баксов 💵" in log_path.read_text(encoding="utf-8")


def test_nothing_written_without_setup(tmp_path: Path) -> None:
    close_unrecognized_log()
    log_unrecognized("abc", "no_number", "uz_latn")  # xato bermasligi kerak
    assert not any(tmp_path.iterdir())
