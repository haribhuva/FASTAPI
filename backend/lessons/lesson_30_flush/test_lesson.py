"""These tests check the claims of lesson 30."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import Engine, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.orm.exc import DetachedInstanceError

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import listen, open_library
from lessons.lesson_30_flush.step2_breaks import add_badly, add_copy_to_all_badly
from lessons.lesson_30_flush.step3_better import add_copy_to_all, add_once


@pytest.fixture
def engine(tmp_path: Path) -> Iterator[Engine]:
    engine = open_library(tmp_path)
    yield engine
    engine.dispose()


def number_of_books(session: Session) -> int:
    return session.scalars(select(func.count()).select_from(Book)).one()


def test_a_flush_is_seen_only_by_ourselves(engine: Engine) -> None:
    with Session(engine) as session, Session(engine) as visitor:
        kim = Book(title="Kim", author="Rudyard Kipling")
        session.add(kim)
        assert kim.id is None
        session.flush()
        assert kim.id == 3
        assert number_of_books(session) == 3
        assert number_of_books(visitor) == 2
        session.commit()
        assert number_of_books(visitor) == 3


def test_a_question_sends_the_changes_first(engine: Engine) -> None:
    question = select(Book.copies).where(Book.id == 1)
    with Session(engine) as session:
        dune = session.get(Book, 1)
        dune.copies = 9
        with session.no_autoflush:
            assert session.scalars(question).one() == 1
        assert session.scalars(question).one() == 9


def test_an_unfinished_book_is_sent_too_early(engine: Engine) -> None:
    with Session(engine) as session, pytest.raises(IntegrityError):
        add_badly(session, "Kim", "Rudyard Kipling")
    with Session(engine) as session:
        assert add_once(session, "Kim", "Rudyard Kipling").id == 3
        assert add_once(session, "Kim", "Rudyard Kipling") is None


@pytest.mark.parametrize("expire", [True, False])
def test_reading_after_the_end(engine: Engine, expire: bool) -> None:
    new_session = sessionmaker(engine, expire_on_commit=expire)
    with new_session() as session:
        dune = session.get(Book, 1)
        session.commit()
    if expire:
        with pytest.raises(DetachedInstanceError):
            print(dune.title)
    else:
        assert dune.title == "Dune"


def test_a_commit_in_a_loop_sends_far_more(engine: Engine) -> None:
    with Session(engine) as session:
        session.add_all(Book(title=f"Book {n}", author="A") for n in range(8))
        session.commit()
        books = list(session.scalars(select(Book)))
        commands = listen(engine)
        assert len(add_copy_to_all_badly(session, books)) == 10
        assert len(commands) == 29
    with Session(engine) as session:
        books = list(session.scalars(select(Book)))
        commands.clear()
        assert len(add_copy_to_all(session, books)) == 10
        assert len(commands) == 1
