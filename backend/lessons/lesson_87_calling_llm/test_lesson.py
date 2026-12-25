"""These tests check the claims of lesson 87. More are in app/test_llm.py."""

import pytest

from app.fake_llm import FakeModel
from app.llm import Prompt
from app.settings import Settings
from lessons.lesson_87_calling_llm.measure import visit


def test_the_fake_always_says_the_same() -> None:
    prompt = Prompt("Be kind.", [{"role": "user", "content": "Hello!"}])
    assert FakeModel().answer(prompt) == FakeModel().answer(prompt)
    assert FakeModel().answer(prompt).text == "You said: Hello!"


def test_too_few_tokens_cut_the_answer() -> None:
    long = Prompt("", [{"role": "user", "content": "word " * 100}], most_tokens=10)
    reply = FakeModel().answer(long)
    assert (reply.stopped, reply.tokens_out) == ("too_long", 10)


def test_slow_questions_block_everybody_without_a_limit() -> None:
    statuses, waited = visit("step2_breaks", seconds=2)
    assert statuses == {200: 60}
    assert waited > 0.5


def test_with_seats_the_others_do_not_notice() -> None:
    statuses, waited = visit("step3_better", seconds=2)
    assert statuses == {200: 10, 503: 50}
    assert waited < 0.5


def test_the_key_is_never_printed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LIBRARY_AI_KEY", "sk-very-secret")
    assert "very-secret" not in f"{Settings()} {Settings()!r}"
