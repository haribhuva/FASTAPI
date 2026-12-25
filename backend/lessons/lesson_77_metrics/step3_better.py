"""Step 3: count in classes, with few labels. And follow one visit step by step."""

import re

from opentelemetry.sdk.trace import ReadableSpan, TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from prometheus_client import CollectorRegistry, Histogram, generate_latest

from lessons.lesson_77_metrics.library import an_hour, borrow_page

BORDERS = (0.025, 0.05, 0.1, 0.5, 1, 2.5)


def count_in_classes(visits: list[tuple[str, float]]) -> CollectorRegistry:
    registry = CollectorRegistry()
    seconds = Histogram(
        "visit_seconds",
        "Time of the visits",
        ["route"],
        buckets=BORDERS,
        registry=registry,
    )
    for path, needed in visits:
        route = re.sub(r"\d+", "{book_id}", path)
        seconds.labels(route).observe(needed)
    return registry


def percentile_from(registry: CollectorRegistry, percent: float) -> float:
    """In which class is this visitor? Return its upper border in seconds."""
    labels = {"route": "/books/{book_id}"}
    number = registry.get_sample_value("visit_seconds_count", labels)
    for border in BORDERS:
        name = {**labels, "le": str(float(border))}
        if registry.get_sample_value("visit_seconds_bucket", name) >= (
            number * percent / 100
        ):
            return border
    return float("inf")


def follow_one_visit() -> list[ReadableSpan]:
    """Record a visit as a tree of spans."""
    memory = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(memory))
    borrow_page(provider.get_tracer("lesson").start_as_current_span)
    return sorted(memory.get_finished_spans(), key=lambda span: span.start_time)


def draw(spans: list[ReadableSpan]) -> list[str]:
    """One line for each span, further to the right if it lies inside another one."""
    depth: dict[int, int] = {}
    lines = []
    for span in spans:
        inside = depth[span.parent.span_id] + 1 if span.parent else 0
        depth[span.context.span_id] = inside
        needed = (span.end_time - span.start_time) / 1e6
        lines.append(f"{'  ' * inside + span.name:20} {needed:6.0f} ms")
    return lines


if __name__ == "__main__":
    registry = count_in_classes(an_hour())
    page = generate_latest(registry).decode()
    print("\n".join(line for line in page.splitlines() if "_bucket" in line))
    print("lines on the page:", len(page.splitlines()))
    for percent in (50, 95, 99):
        print(f"p{percent}: at most {percentile_from(registry, percent)} s")
    print("\n".join(draw(follow_one_visit())))
