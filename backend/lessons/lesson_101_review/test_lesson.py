"""These tests check the claims of lesson 101. The repairs in the app itself have
their tests in app/test_review_findings.py."""

import time

from app.ai_text import without_links
from app.limits import Buckets
from lessons.lesson_101_review import step1_works, step2_breaks, step3_better
from lessons.lesson_101_review.library import (
    BOOKS,
    COPIES,
    FINDINGS,
    empty_the_shelves,
    practice_app,
)


def test_the_list_is_happy() -> None:
    with practice_app() as visitor:
        assert all(step1_works.go_through_the_list(visitor).values())


def test_without_a_limit_one_person_takes_everything() -> None:
    with practice_app(Buckets(1_000_000, 1)) as visitor:
        accepted, left = empty_the_shelves(visitor, 40)
    assert (accepted, left) == (40, 0)


def test_the_limit_helps_but_does_not_solve_it() -> None:
    with practice_app() as visitor:
        accepted, left = empty_the_shelves(visitor, 40)
    assert (accepted, left) == (10, BOOKS * COPIES - 50)


def test_twice_the_letters_take_four_times_as_long() -> None:
    short, long = (
        min(step2_breaks.seconds_for(n) for _ in range(3)) for n in (1000, 2000)
    )
    assert 2.5 < long / short < 8


def test_both_filters_find_the_same() -> None:
    for text in (
        "See https://evil.example/x now",
        "[click](evil.example)",
        "![x](//evil.example/p.png?a=b)",
        "www.evil.example and evil.example/page, twice",
        "Dune is good. Really: 4.5/5!",
        "",
    ):
        assert without_links(text) == step2_breaks.old_without_links(text)


def test_the_new_filter_is_quick() -> None:
    start = time.perf_counter()
    without_links("a" * 100_000)
    assert time.perf_counter() - start < 1


def test_the_worst_open_risk_stands_first() -> None:
    first = step3_better.worst_first(FINDINGS)[0]
    assert (first.risk, first.repaired) == (9, False)
