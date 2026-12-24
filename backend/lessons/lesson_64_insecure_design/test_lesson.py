"""Misuse tests. TRY=step1_works runs them against the version without a design."""

import importlib
import os
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from lessons.lesson_64_insecure_design.library import (
    Book,
    Loan,
    RefusedError,
    fill,
    in_memory,
)
from lessons.lesson_64_insecure_design.step2_breaks import borrow_everything

step = os.environ.get("TRY", "step3_better")
lend = importlib.import_module(f"lessons.lesson_64_insecure_design.{step}").lend


@pytest.fixture
def session() -> Iterator[Session]:
    with Session(in_memory()) as session:
        yield session


def test_a_normal_loan_works(session: Session) -> None:
    lend(session, book_id=1, member_id=2)
    assert session.get_one(Book, 1).copies == 39


def test_one_member_cannot_empty_the_shelf(session: Session) -> None:
    assert borrow_everything(session, lend) == 5
    lend(session, book_id=1, member_id=2)


def test_nobody_gets_the_same_book_twice(session: Session) -> None:
    lend(session, book_id=1, member_id=1)
    with pytest.raises(RefusedError):
        lend(session, book_id=1, member_id=1)


def test_the_limit_holds_when_all_requests_come_at_once(postgres: Engine) -> None:
    fill(postgres)
    start = Barrier(10)

    def borrow(book_id: int) -> None:
        with Session(postgres) as session:
            session.connection()
            start.wait()
            try:
                lend(session, book_id, member_id=1)
            except RefusedError:
                pass

    with ThreadPoolExecutor(10) as pool:
        list(pool.map(borrow, range(2, 12)))
    with Session(postgres) as session:
        assert session.scalar(select(func.count()).select_from(Loan)) == 5
