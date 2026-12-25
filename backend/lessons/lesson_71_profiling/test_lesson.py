"""These tests check the claims of lesson 71."""

import json
import timeit

from lessons.lesson_71_profiling import step1_works, step2_breaks, step3_better
from lessons.lesson_71_profiling.library import LOANS, load_test


def test_all_three_say_the_same() -> None:
    first = json.loads(step1_works.report())
    assert json.loads(step2_breaks.report()) == first
    assert json.loads(step3_better.report()) == first


def test_the_profiler_names_the_real_culprit() -> None:
    assert step3_better.slowest_parts(step1_works.report)[0] == "find_readers"


def test_after_the_repair_it_is_another_part() -> None:
    assert step3_better.slowest_parts(step3_better.report)[0] != "find_readers"


def test_the_repaired_part_is_many_times_faster() -> None:
    before = min(timeit.repeat(lambda: step1_works.find_readers(LOANS), number=5))
    after = min(timeit.repeat(lambda: step3_better.find_readers(LOANS), number=5))
    assert after * 5 < before


def test_the_load_test_counts_and_describes() -> None:
    result = load_test(lambda: None, visitors=2, seconds=0.05)
    assert result.each_second > 0
    assert result.p50 <= result.p99
