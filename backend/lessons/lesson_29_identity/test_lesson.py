"""These tests check the claims of lesson 29."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import Engine, select
from sqlalchemy.orm import Session, sessionmaker

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import listen, open_library, state
from lessons.lesson_29_identity.step3_better import set_copies


@pytest.fixture
def engine(tmp_path: Path) -> Iterator[Engine]:
    engine = open_library(tmp_path)
    yield engine
    engine.dispose()


def test_one_row_is_one_object_and_get_asks_once(engine: Engine) -> None:
    commands = listen(engine)
    with Session(engine) as session:
        book = session.get(Book, 1)
        assert session.get(Book, 1) is book
        assert len(commands) == 1
        assert session.scalars(select(Book).where(Book.id == 1)).one() is book
        assert len(commands) == 2


def test_an_object_that_nobody_uses_can_leave_the_desk(engine: Engine) -> None:
    commands = listen(engine)
    with Session(engine) as session:
        session.get(Book, 1)
        session.get(Book, 1)
    assert len(commands) == 2


def test_the_states(engine: Engine) -> None:
    with Session(engine) as session:
        book = Book(title="Kim", author="Rudyard Kipling")
        assert state(book) == "transient"
        session.add(book)
        assert state(book) == "pending"
        session.commit()
        assert state(book) == "persistent"
        session.delete(book)
        session.flush()
        assert state(book) == "deleted"
        session.rollback()
        assert state(book) == "persistent"
    assert state(book) == "detached"


def test_changes_are_collected(engine: Engine) -> None:
    with Session(engine) as session:
        dune, emma = session.get(Book, 1), session.get(Book, 2)
        commands = listen(engine)
        dune.copies = 5
        dune.author = "F. Herbert"
        emma.copies = 2
        assert len(session.dirty) == 2
        session.commit()
    assert commands == ["UPDATE books SET author=?, copies=? WHERE books.id = ?"]


def test_an_old_copy_stays_until_we_ask_clearly(engine: Engine) -> None:
    new_session = sessionmaker(engine)
    question = select(Book).where(Book.id == 2)
    with new_session() as asha:
        emma = asha.get(Book, 2)
        set_copies(new_session, 2, 0)
        assert asha.scalars(question).one().copies == 2
        asha.refresh(emma)
        assert emma.copies == 0
        set_copies(new_session, 2, 7)
        asha.scalars(question.execution_options(populate_existing=True)).one()
        assert emma.copies == 7


def test_refresh_throws_away_unsaved_changes(engine: Engine) -> None:
    with Session(engine) as session:
        dune = session.get(Book, 1)
        dune.copies = 50
        session.refresh(dune)
        assert dune.copies == 1


def test_a_change_of_a_detached_object_is_not_saved(engine: Engine) -> None:
    with Session(engine) as session:
        dune = session.get(Book, 1)
    dune.copies = 99
    with Session(engine) as session:
        assert session.get(Book, 1).copies == 1


def test_after_a_commit_the_object_is_read_again(engine: Engine) -> None:
    new_session = sessionmaker(engine)
    with new_session() as asha:
        emma = asha.get(Book, 2)
        asha.commit()
        set_copies(new_session, 2, 0)
        assert emma.copies == 0
