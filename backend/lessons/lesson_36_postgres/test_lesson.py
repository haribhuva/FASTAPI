"""These tests check the claims of lesson 36."""

from pathlib import Path

from sqlalchemy import Engine, inspect
from sqlalchemy.orm import Session

from app.practice_database import PRACTICE
from lessons.lesson_36_postgres.library import Book, fill, open_sqlite
from lessons.lesson_36_postgres.step2_breaks import try_commands, two_librarians


def test_sqlite_accepts_nearly_everything(tmp_path: Path) -> None:
    engine = open_sqlite(tmp_path)
    fill(engine)
    assert "locked" in two_librarians(engine)
    assert list(try_commands(engine).values()) == [
        "accepted",
        "accepted",
        "answer: ['Dune']",
    ]
    engine.dispose()


def test_postgres_checks_and_does_not_block_other_rows(postgres: Engine) -> None:
    fill(postgres)
    assert two_librarians(postgres) == "Ravi: saved"
    word, long_title, search = try_commands(postgres).values()
    assert word.startswith("refused: invalid input syntax for type integer")
    assert long_title.startswith("refused: value too long")
    assert search == "answer: []"


def test_the_practice_database_is_empty_and_not_the_real_one(postgres: Engine) -> None:
    assert postgres.url.database == PRACTICE
    assert inspect(postgres).get_table_names() == []


def test_a_used_number_does_not_come_back(postgres: Engine) -> None:
    fill(postgres)
    with Session(postgres) as session:
        session.delete(session.get_one(Book, 2))
        session.commit()
        book = Book(title="Kim", copies=1)
        session.add(book)
        session.commit()
        assert book.id == 3
