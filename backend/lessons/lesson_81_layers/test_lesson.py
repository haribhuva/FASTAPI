"""These tests check the claims of lesson 81."""

import inspect

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from lessons.lesson_81_layers import step1_works, step2_breaks, step3_better
from lessons.lesson_81_layers.library import CannotLendError, Loan, make_library
from lessons.lesson_81_layers.too_much import BookManager, BookRepository, BookService

THREE = [(1, 7), (2, 7), (3, 7)]


@pytest.mark.parametrize("module", [step1_works, step3_better])
def test_visitors_see_no_difference(module) -> None:  # noqa: ANN001
    client = TestClient(module.make_app(make_library()))
    answers = [
        client.post("/loans", params={"book_id": book, "member_id": member})
        for book, member in THREE
    ]
    assert [answer.status_code for answer in answers] == [201, 201, 409]
    assert answers[2].json() == {"detail": "too many loans"}


def test_the_copied_rule_is_old() -> None:
    assert step2_breaks.lend_at_night(make_library(), THREE) == 3
    assert step3_better.lend_at_night(make_library(), THREE) == 2


def test_the_rule_can_be_tested_without_any_web() -> None:
    with Session(make_library()) as db:
        step3_better.lend_book(db, book_id=1, member_id=7)
        with pytest.raises(CannotLendError, match="no copy"):
            step3_better.lend_book(db, book_id=1, member_id=8)
        db.rollback()
        # The service did not commit, so everything can still be taken back.
        assert db.scalar(select(func.count()).select_from(Loan)) == 0


def test_the_service_knows_nothing_about_http() -> None:
    code = inspect.getsource(step3_better.lend_book)
    assert "HTTPException" not in code
    assert "commit()" not in code


def test_three_layers_do_the_same_as_one_line() -> None:
    with Session(make_library()) as db:
        manager = BookManager(BookService(BookRepository(db)))
        assert manager.get(1).title == "Dune"
