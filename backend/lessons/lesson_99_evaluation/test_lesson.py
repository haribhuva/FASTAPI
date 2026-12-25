"""These tests check the claims of lesson 99."""

from app.check_answers import GOOD_ENOUGH, report, run
from app.fake_llm import FakeModel
from app.meaning import FakeEmbedder
from lessons.lesson_99_evaluation.step2_breaks import without_border
from lessons.lesson_99_evaluation.step3_better import compare


def test_our_library_is_good_enough() -> None:
    assert report(run(FakeModel(), FakeEmbedder()))["good answers"] >= GOOD_ENOUGH


def test_one_question_shows_nothing_and_all_show_it() -> None:
    before, after = run(FakeModel(), FakeEmbedder()), run(FakeModel(), without_border())
    assert before[0].good and after[0].good
    numbers = report(after)
    assert numbers["rightly no answer"] == 0
    assert numbers["good answers"] < GOOD_ENOUGH
    _, worse = compare(before, after)
    assert "How do I repair the brakes of my car?" in worse


def test_a_silent_model_is_bad_but_never_wrong_about_nothing() -> None:
    numbers = report(run(FakeModel(["NOTHING"] * 16), FakeEmbedder()))
    assert numbers["right book named"] == 0
    assert numbers["rightly no answer"] == 1
