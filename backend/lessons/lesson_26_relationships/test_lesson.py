"""These tests check the claims of lesson 26."""

import sqlite3
from collections.abc import Iterator
from contextlib import closing

import pytest

from lessons.lesson_26_relationships.step1_works import WHO_HAS_WHAT
from lessons.lesson_26_relationships.step2_breaks import make_wide_table
from lessons.lesson_26_relationships.step3_better import (
    LOANS_OF_EACH_BOOK,
    open_full_library,
)


@pytest.fixture
def db() -> Iterator[sqlite3.Connection]:
    with closing(open_full_library()) as connection:
        yield connection


def test_a_join_puts_the_facts_together(db: sqlite3.Connection) -> None:
    rows = [tuple(row) for row in db.execute(WHO_HAS_WHAT)]
    assert rows[0] == ("Asha", "Dune", "2026-03-10")
    assert len(rows) == 3


def test_an_address_changes_everywhere_at_once(db: sqlite3.Connection) -> None:
    changed = db.execute("UPDATE members SET email = 'new' WHERE id = 1")
    assert changed.rowcount == 1
    question = (
        "SELECT DISTINCT members.email FROM loans"
        " JOIN members ON members.id = loans.member_id WHERE members.name = 'Asha'"
    )
    assert [row[0] for row in db.execute(question)] == ["new"]


def test_a_wide_table_can_hold_two_truths() -> None:
    with closing(sqlite3.connect(":memory:")) as wide:
        make_wide_table(wide)
        wide.execute("UPDATE loans SET email = 'new' WHERE id = 1")
        question = "SELECT DISTINCT email FROM loans WHERE member = 'Asha'"
        assert len(wide.execute(question).fetchall()) == 2


@pytest.mark.parametrize(
    "command",
    [
        "INSERT INTO loans VALUES (4, 999, 1, '2026-03-10')",
        "INSERT INTO loans VALUES (4, 1, 999, '2026-03-10')",
        "DELETE FROM books WHERE id = 1",
        "INSERT INTO reviews VALUES (1, 1, 6)",
    ],
)
def test_the_tables_refuse_what_cannot_be_true(
    db: sqlite3.Connection, command: str
) -> None:
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(command)


def test_reviews_belong_to_a_pair_and_go_with_the_book(db: sqlite3.Connection) -> None:
    db.execute("INSERT INTO reviews VALUES (3, 1, 5), (3, 2, 4), (1, 1, 3)")
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO reviews VALUES (3, 1, 1)")
    db.execute("DELETE FROM books WHERE id = 3")
    assert db.execute("SELECT count(*) FROM reviews").fetchone()[0] == 1


def test_a_left_join_keeps_books_without_loans(db: sqlite3.Connection) -> None:
    def count(question: str) -> dict[str, int]:
        return {row["title"]: row["loans"] for row in db.execute(question)}

    assert count(LOANS_OF_EACH_BOOK) == {"Dune": 1, "Emma": 2, "Kim": 0}
    normal = LOANS_OF_EACH_BOOK.replace("LEFT JOIN", "JOIN")
    assert count(normal) == {"Dune": 1, "Emma": 2}
    trap = LOANS_OF_EACH_BOOK.replace("count(loans.id)", "count(*)")
    assert count(trap) == {"Dune": 1, "Emma": 2, "Kim": 1}


def test_sqlite_checks_references_only_on_request() -> None:
    with closing(sqlite3.connect(":memory:")) as db:
        assert db.execute("PRAGMA foreign_keys").fetchone()[0] == 0


def test_the_check_cannot_be_switched_on_in_a_transaction() -> None:
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE books (id INTEGER PRIMARY KEY) STRICT")
        db.execute("INSERT INTO books VALUES (1)")
        db.execute("PRAGMA foreign_keys = ON")
        assert db.execute("PRAGMA foreign_keys").fetchone()[0] == 0
