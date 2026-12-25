"""These tests check the claims of lesson 77."""

from prometheus_client import generate_latest

from lessons.lesson_70_latency.step1_works import percentile
from lessons.lesson_77_metrics.library import an_hour
from lessons.lesson_77_metrics.step2_breaks import count_paths
from lessons.lesson_77_metrics.step3_better import (
    count_in_classes,
    draw,
    follow_one_visit,
    percentile_from,
)


def test_a_path_as_a_label_grows_without_end() -> None:
    few = generate_latest(count_paths(["/books/1"] * 1_000))
    many = generate_latest(count_paths([f"/books/{n}" for n in range(1_000)]))
    assert len(many) > 20 * len(few)


def test_the_classes_know_the_percentile_roughly() -> None:
    hour = an_hour()
    registry = count_in_classes(hour)
    seconds = [needed for _, needed in hour]
    for percent, lower in ((50, 0), (95, 0.025), (99, 1)):
        assert (
            lower < percentile(seconds, percent) <= percentile_from(registry, percent)
        )


def test_the_trace_shows_the_slow_step() -> None:
    spans = follow_one_visit()
    assert [span.name for span in spans][0] == "borrow"
    inner = [span for span in spans if span.name not in {"borrow", "lend the book"}]
    slowest = max(inner, key=lambda span: span.end_time - span.start_time)
    assert slowest.name == "lock member"
    assert len({span.context.trace_id for span in spans}) == 1
    assert draw(spans)[3].startswith("    lock member")
