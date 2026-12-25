"""These tests check the claims of lesson 88. More are in app/test_ask.py."""

import httpx2

from lessons.lesson_88_streaming_ai.library import running
from lessons.lesson_88_streaming_ai.measure import QUESTION, words_after_leaving


def test_step_2_hides_a_failure_and_step_3_answers_503() -> None:
    with running("step2_breaks") as (address, claude):
        claude.statuses = [500, 500]
        answer = httpx2.get(f"{address}/ask", params=QUESTION)
        assert (answer.status_code, answer.text) == (200, "")
    with running("step3_better") as (address, claude):
        claude.statuses = [500, 500]
        assert httpx2.get(f"{address}/ask", params=QUESTION).status_code == 503


def test_step_3_names_the_end() -> None:
    with running("step3_better") as (address, claude):
        claude.seconds_per_piece = 0
        text = httpx2.get(f"{address}/ask", params=QUESTION).text
    assert text.count("event: piece") == 100
    assert text.endswith('event: end\ndata: {"stopped": "finished"}\n\n')


def test_the_model_stops_when_the_visitor_leaves() -> None:
    assert words_after_leaving("step3_better") < 30
