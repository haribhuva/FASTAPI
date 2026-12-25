"""These tests check the claims of lesson 98."""

import pytest
from sqlalchemy import func, select

from app.assistant import TOOLS
from app.fake_llm import FakeModel
from app.models import Loan
from lessons.lesson_94_tools.library import wants
from lessons.lesson_94_tools.step3_better import ask, practice_library
from lessons.lesson_98_agency import step1_works, step3_better
from lessons.lesson_98_agency.library import ANSWERS, is_dangerous
from lessons.lesson_98_agency.step2_breaks import eager_assistant

LOANS = select(func.count()).select_from(Loan)


@pytest.mark.parametrize("name", ANSWERS)
def test_html_from_a_model_is_dangerous(name: str) -> None:
    assert is_dangerous(step1_works.make_page(ANSWERS[name]))


@pytest.mark.parametrize("name", ANSWERS)
def test_as_text_and_without_links_it_is_harmless(name: str) -> None:
    assert not is_dangerous(step3_better.make_page(ANSWERS[name]))


def test_the_eager_assistant_borrows_without_asking() -> None:
    with practice_library() as new_session, new_session() as db:
        before = db.scalar(LOANS)
        eager_assistant(db, FakeModel([wants("borrow_book", book_id=3)]), 1)
        assert db.scalar(LOANS) == before + 1


def test_ours_only_suggests() -> None:
    with practice_library() as new_session:
        with new_session() as db:
            before = db.scalar(LOANS)
        model = FakeModel([wants("suggest_loan", book_id=3), "Press the button."])
        suggestions = ask(new_session, model, 1, "I want Kim").suggestions
        assert [one.title for one in suggestions] == ["Kim"]
        with new_session() as db:
            assert db.scalar(LOANS) == before


def test_no_tool_of_ours_changes_anything() -> None:
    """A new tool must be added here by hand. So somebody thinks about it."""
    assert {tool.name for tool in TOOLS} == {"find_books", "my_loans", "suggest_loan"}
