"""These tests check the claims of lesson 28."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import Engine, event, insert, select
from sqlalchemy.exc import IntegrityError, NoResultFound, PendingRollbackError
from sqlalchemy.orm import Session, sessionmaker

from lessons.lesson_28_core_orm.models import Base, Book, Loan, make_engine
from lessons.lesson_28_core_orm.step2_breaks import count_copies_badly
from lessons.lesson_28_core_orm.step3_better import count_copies, lend


@pytest.fixture
def engine(tmp_path: Path) -> Iterator[Engine]:
    engine = make_engine(tmp_path / "library.db")
    Base.metadata.create_all(engine)
    with engine.begin() as connection:
        books = [
            {"title": "Dune", "author": "Frank Herbert"},
            {"title": "Emma", "author": "Jane Austen", "copies": 2},
        ]
        for book in books:
            connection.execute(insert(Book).values(book))
    yield engine
    engine.dispose()


def test_core_gives_rows_and_the_orm_gives_objects(engine: Engine) -> None:
    question = select(Book).where(Book.id == 1)
    with engine.connect() as connection:
        assert not isinstance(connection.execute(question).one()[0], Book)
    with Session(engine) as session:
        assert isinstance(session.scalars(question).one(), Book)


def test_a_changed_attribute_becomes_an_update(engine: Engine) -> None:
    commands = []

    @event.listens_for(engine, "before_cursor_execute")
    def write_down(connection, cursor, command, *rest) -> None:  # noqa: ANN001, ANN002
        commands.append(command)

    with Session(engine) as session:
        session.get(Book, 1).copies = 7
        session.commit()
    assert commands[-1] == "UPDATE books SET copies=? WHERE books.id = ?"
    with Session(engine) as session:
        assert session.get(Book, 1).copies == 7


def test_a_misspelled_column_is_an_error_at_once() -> None:
    with pytest.raises(AttributeError):
        select(Book.titel)


def test_one_wants_exactly_one(engine: Engine) -> None:
    with Session(engine) as session, pytest.raises(NoResultFound):
        session.scalars(select(Book).where(Book.id == 99)).one()


def test_the_default_is_filled_in_by_python(engine: Engine) -> None:
    with pytest.raises(IntegrityError), engine.begin() as connection:
        connection.exec_driver_sql("INSERT INTO books (title, author) VALUES ('A','B')")


def test_a_failed_session_refuses_the_next_visitor(engine: Engine) -> None:
    with Session(engine) as everybody:
        everybody.add(Loan(book_id=999, member="Asha"))
        with pytest.raises(IntegrityError):
            everybody.commit()
        with pytest.raises(PendingRollbackError):
            everybody.get(Book, 1)
        everybody.rollback()
        assert everybody.get(Book, 1).title == "Dune"


def test_each_job_has_its_own_session(engine: Engine) -> None:
    new_session = sessionmaker(engine)
    with pytest.raises(IntegrityError):
        lend(new_session, 999, "Asha")
    lend(new_session, 1, "Ravi")
    with new_session() as session:
        assert session.scalars(select(Loan.member)).all() == ["Ravi"]


def test_both_ways_of_counting_agree(engine: Engine) -> None:
    with Session(engine) as session:
        assert count_copies(session) == count_copies_badly(session) == 3


def test_the_class_checks_nothing_but_the_table_does(engine: Engine) -> None:
    with Session(engine) as session:
        session.add(Book(title="Kim"))
        with pytest.raises(IntegrityError):
            session.commit()


def test_a_misspelled_attribute_is_lost_quietly(engine: Engine) -> None:
    with Session(engine) as session:
        session.get(Book, 1).titel = "x"
        session.commit()
        assert session.get(Book, 1).title == "Dune"


def test_two_sessions_can_lend_the_last_copy_twice(engine: Engine) -> None:
    with Session(engine) as asha, Session(engine) as ravi:
        for_asha, for_ravi = asha.get(Book, 1), ravi.get(Book, 1)
        assert for_asha.copies == for_ravi.copies == 1
        for_asha.copies -= 1
        for_ravi.copies -= 1
        asha.add(Loan(book_id=1, member="Asha"))
        asha.commit()
        ravi.add(Loan(book_id=1, member="Ravi"))
        ravi.commit()
    with Session(engine) as session:
        assert len(session.scalars(select(Loan)).all()) == 2
