"""Proves the claims made in lesson 5."""

import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import pytest

from lessons.lesson_05_context_generators.step1_works import read_titles
from lessons.lesson_05_context_generators.step3_better import (
    ReadingRoom,
    count_pages,
    use_room,
)


def test_the_broken_version_punishes_the_next_visitor() -> None:
    result = subprocess.run(
        [sys.executable, str(Path(__file__).parent / "step2_breaks.py")],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "Meera failed: The room is still locked" in result.stdout


def test_the_room_is_unlocked_after_a_failure() -> None:
    room = ReadingRoom()
    with pytest.raises(ValueError):
        count_pages(room, "many")
    assert room.locked is False
    assert count_pages(room, "288") == 288


def test_the_room_is_locked_during_the_work() -> None:
    room = ReadingRoom()
    with use_room(room):
        assert room.locked is True
    assert room.locked is False


def test_without_finally_the_room_stays_locked() -> None:
    @contextmanager
    def careless(room: ReadingRoom) -> Iterator[None]:
        room.lock()
        yield
        room.unlock()

    room = ReadingRoom()
    with pytest.raises(ValueError), careless(room):
        int("many")
    assert room.locked is True


def test_a_generator_hands_over_one_title_at_a_time(tmp_path: Path) -> None:
    books = tmp_path / "books.txt"
    books.write_text("Dune\nEmma\n")
    titles = read_titles(books)
    assert next(titles) == "Dune"
    assert next(titles) == "Emma"
    # A finished generator is empty. It does not start again.
    assert list(titles) == []


def test_a_generator_has_no_length(tmp_path: Path) -> None:
    books = tmp_path / "books.txt"
    books.write_text("Dune\n")
    with pytest.raises(TypeError):
        len(read_titles(books))
