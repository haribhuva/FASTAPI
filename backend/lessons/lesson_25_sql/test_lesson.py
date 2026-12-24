"""These tests check the claims of lesson 25."""

import sqlite3
import subprocess
import sys
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import pytest

from lessons.lesson_25_sql import step1_works, step2_breaks
from lessons.lesson_25_sql.step3_better import (
    add_book,
    change_copies,
    find_by_title,
    open_library,
)


@pytest.fixture
def db() -> Iterator[sqlite3.Connection]:
    """An empty library in memory. It disappears after the test."""
    with closing(open_library(":memory:")) as connection:
        yield connection


def test_books_are_still_there_after_closing(tmp_path: Path) -> None:
    file = tmp_path / "library.db"
    with closing(sqlite3.connect(file)) as first:
        first.execute(step1_works.MAKE_TABLE)
        step1_works.add_book(first, "Emma", "Jane Austen", 2)
    with closing(sqlite3.connect(file)) as second:
        assert step1_works.find_book(second, 1) == (1, "Emma", "Jane Austen", 2)
        assert step1_works.find_book(second, 2) is None


def test_without_commit_the_book_is_lost(tmp_path: Path) -> None:
    file = tmp_path / "library.db"
    with closing(sqlite3.connect(file)) as first:
        first.execute(step1_works.MAKE_TABLE)
        first.execute("INSERT INTO books (title) VALUES ('Emma')")
    with closing(sqlite3.connect(file)) as second:
        assert second.execute("SELECT * FROM books").fetchall() == []


def test_a_crash_spoils_the_json_file(tmp_path: Path) -> None:
    file = tmp_path / "books.json"
    step2_breaks.save_as_json(file)
    assert step2_breaks.can_be_read(file)
    step2_breaks.crash_while_saving(file)
    assert not step2_breaks.can_be_read(file)


def test_a_crash_does_not_spoil_the_table(tmp_path: Path) -> None:
    file = tmp_path / "library.db"
    with closing(open_library(file)) as db, db:
        books = [(str(n), f"Book {n}", "A") for n in range(100_000)]
        db.executemany(
            "INSERT INTO books (isbn, title, author) VALUES (?, ?, ?)", books
        )
    # The program changes every book, and is killed before it can commit.
    # A tiny cache makes SQLite write to the file before the commit.
    program = (
        "import sqlite3, time\n"
        f"db = sqlite3.connect({str(file)!r})\n"
        "db.execute('PRAGMA cache_size = 10')\n"
        "db.execute('UPDATE books SET copies = 77')\n"
        "print('changed', flush=True)\n"
        "time.sleep(60)\n"
    )
    writer = subprocess.Popen([sys.executable, "-c", program], stdout=subprocess.PIPE)
    assert writer.stdout is not None
    assert writer.stdout.readline() == b"changed\n"
    writer.kill()
    writer.communicate()
    assert (tmp_path / "library.db-journal").exists()
    with closing(open_library(file)) as db:
        question = "SELECT count(*), max(copies) FROM books"
        assert tuple(db.execute(question).fetchone()) == (100_000, 1)
        assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"


def test_glued_text_breaks_and_leaks(db: sqlite3.Connection) -> None:
    add_book(db, "111", "Emma", "Jane Austen")
    with pytest.raises(sqlite3.OperationalError):
        step2_breaks.find_by_title_badly(db, "The Handmaid's Tale")
    assert len(step2_breaks.find_by_title_badly(db, "x' OR 'a' = 'a")) == 1
    assert find_by_title(db, "x' OR 'a' = 'a") == []


@pytest.mark.parametrize(
    "book",
    [
        ("111", "Emma", "Jane Austen", 2),
        ("333", None, "Nobody", 1),
        ("333", "", "Nobody", 1),
        ("444", "Dune", "Frank Herbert", -1),
        ("555", "Dune", "Frank Herbert", "many"),
    ],
)
def test_the_table_refuses_bad_books(db: sqlite3.Connection, book: tuple) -> None:
    add_book(db, "111", "Persuasion", "Jane Austen")
    with pytest.raises(sqlite3.IntegrityError):
        add_book(db, *book)
    assert db.execute("SELECT count(*) FROM books").fetchone()[0] == 1


def test_a_change_says_whether_the_book_exists(db: sqlite3.Connection) -> None:
    number = add_book(db, "111", "Emma", "Jane Austen", copies=0)
    assert change_copies(db, number, 3)
    assert find_by_title(db, "Emma")[0]["copies"] == 3
    assert not change_copies(db, 99, 3)


def test_an_update_without_where_changes_everything(db: sqlite3.Connection) -> None:
    for n in range(3):
        add_book(db, str(n), "Emma", "Jane Austen")
    assert db.execute("UPDATE books SET copies = 9").rowcount == 3


def test_the_last_number_can_be_used_again(db: sqlite3.Connection) -> None:
    assert add_book(db, "111", "Emma", "Jane Austen") == 1
    db.execute("DELETE FROM books WHERE id = 1")
    assert add_book(db, "222", "Dune", "Frank Herbert") == 1


@pytest.mark.parametrize(("column", "way"), [("id", "SEARCH"), ("title", "SCAN")])
def test_only_the_key_is_found_without_reading_all(
    db: sqlite3.Connection, column: str, way: str
) -> None:
    plan = f"EXPLAIN QUERY PLAN SELECT * FROM books WHERE {column} = ?"
    assert db.execute(plan, (1,)).fetchone()["detail"].startswith(way)
