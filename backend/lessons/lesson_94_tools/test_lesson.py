"""These tests check the claims of lesson 94. More are in app/test_assistant.py."""

import pytest

from app.assistant import MOST_ROUNDS
from app.errors import AiAnswerUnusableError
from app.fake_llm import FakeModel
from lessons.lesson_94_tools.library import TinyLibrary, wants
from lessons.lesson_94_tools.measure import cost_of
from lessons.lesson_94_tools.step1_works import talk
from lessons.lesson_94_tools.step2_breaks import obey
from lessons.lesson_94_tools.step3_better import ask, practice_library


def test_the_result_reaches_the_model() -> None:
    model = FakeModel([wants("count_books"), "We have 3 books."])
    assert talk(model, "How many?") == "We have 3 books."
    assert model.prompts[1].messages[-1]["content"][0]["content"] == "3"


def test_blind_obedience_shows_secrets_and_deletes_books() -> None:
    library, model = TinyLibrary(), FakeModel([wants("show_loans", member_id=2), ""])
    obey(model, library, "What does Ben read?")
    assert "Husband" in str(model.prompts[1].messages)
    obey(FakeModel([wants("delete_books"), "Done."]), library, "Tidy up")
    assert library.books == []


def test_our_desk_knows_neither_trick() -> None:
    with practice_library() as new_session:
        for bad in (wants("my_loans", member_id=2), wants("delete_books")):
            model = FakeModel([bad, "Sorry."])
            assert ask(new_session, model, 1, "Please").steps == []
            assert "Emma" not in str(model.prompts)


def test_our_loop_has_an_end() -> None:
    with practice_library() as new_session:
        model = FakeModel([wants("my_loans")] * 99)
        with pytest.raises(AiAnswerUnusableError):
            ask(new_session, model, 1, "Go on")
        assert len(model.prompts) == MOST_ROUNDS


def test_many_rounds_cost_much_more() -> None:
    assert cost_of(20)[0] > 10 * cost_of(4)[0]
