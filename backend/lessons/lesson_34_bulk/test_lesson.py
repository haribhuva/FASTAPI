"""These tests check the claims of lesson 34."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import Engine, delete, func, select, update
from sqlalchemy.exc import InvalidRequestError
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import listen
from lessons.lesson_32_cascades import step2_breaks as cascades
from lessons.lesson_32_cascades.library import make_engine
from lessons.lesson_32_cascades.step3_better import count
from lessons.lesson_34_bulk.library import open_library
from lessons.lesson_34_bulk.step2_breaks import move_copies_badly
from lessons.lesson_34_bulk.step3_better import move_copies


@pytest.fixture
def engine(tmp_path: Path) -> Iterator[Engine]:
    engine = open_library(tmp_path, 100)
    yield engine
    engine.dispose()


def test_one_command_changes_many_rows(engine: Engine) -> None:
    commands = listen(engine)
    with Session(engine) as session:
        by_austen = Book.author == "Jane Austen"
        more = update(Book).where(by_austen).values(copies=Book.copies + 1)
        assert session.execute(more).rowcount == 50
    assert len(commands) == 1


def test_without_telling_the_desk_copies_are_lost(engine: Engine) -> None:
    with Session(engine) as session:
        assert move_copies_badly(session) == (1, 10, 2)


@pytest.mark.parametrize("mode", ["auto", "evaluate", "fetch", False])
def test_every_mode_can_be_right(engine: Engine, mode: str | bool) -> None:
    with Session(engine) as session:
        assert move_copies(session, mode) == 11


@pytest.mark.parametrize(("mode", "seen"), [("evaluate", 1), ("fetch", 7)])
def test_evaluate_trusts_old_values(engine: Engine, mode: str, seen: int) -> None:
    with Session(engine) as session, Session(engine) as visitor:
        book = session.get_one(Book, 2)
        visitor.get_one(Book, 2).copies = 50
        visitor.commit()
        change = update(Book).where(Book.copies > 10).values(copies=7)
        session.execute(change, execution_options={"synchronize_session": mode})
        assert book.copies == seen


def test_auto_tries_evaluate_and_then_fetch(engine: Engine) -> None:
    commands = listen(engine)
    simple = update(Book).where(Book.id == 1).values(copies=3)
    difficult = update(Book).where(func.length(Book.title) == 6).values(copies=3)
    with Session(engine) as session:
        session.execute(simple)
        assert "RETURNING" not in commands[-1]
        session.execute(difficult)
        assert "RETURNING" in commands[-1]
        options = {"synchronize_session": "evaluate"}
        with pytest.raises(InvalidRequestError):
            session.execute(difficult, execution_options=options)


def test_a_bulk_delete_ignores_the_cascade_of_python(tmp_path: Path) -> None:
    engine = make_engine(tmp_path / "bad.db", cascades.BadBase)
    with Session(engine) as session:
        loans = [cascades.BadLoan(member="Asha")]
        session.add(cascades.BadBook(title="Dune", loans=loans))
        session.commit()
        with pytest.raises(Exception, match="FOREIGN KEY"):
            session.execute(delete(cascades.BadBook))
        session.rollback()
        assert count(session, cascades.BadLoan) == 1
    engine.dispose()


def test_a_deleted_object_leaves_the_desk(engine: Engine) -> None:
    with Session(engine) as session:
        book = session.get_one(Book, 1)
        session.execute(delete(Book).where(Book.id == 1))
        assert book not in session
        assert session.scalars(select(Book.id).where(Book.id == 1)).all() == []


@pytest.mark.parametrize("mode", ["auto", "evaluate", "fetch"])
def test_no_mode_can_calculate_from_an_old_object(tmp_path: Path, mode: str) -> None:
    engine = open_library(tmp_path, 10)
    with Session(engine) as session, Session(engine) as visitor:
        book = session.get_one(Book, 2)
        visitor.get_one(Book, 2).copies = 50
        visitor.commit()
        change = update(Book).where(Book.id == 2).values(copies=Book.copies + 1)
        session.execute(change, execution_options={"synchronize_session": mode})
        assert book.copies == 2
        session.expire_all()
        assert book.copies == 51
    engine.dispose()
