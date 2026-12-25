"""What does it cost to count a visit, and to record a span?

Run: uv run python -m lessons.lesson_77_metrics.measure
"""

import timeit
import tracemalloc

from opentelemetry.sdk.trace import TracerProvider
from prometheus_client import CollectorRegistry, Histogram

from lessons.lesson_77_metrics.library import an_hour
from lessons.lesson_77_metrics.step2_breaks import count_paths
from lessons.lesson_77_metrics.step3_better import count_in_classes

TIMES = 100_000


def memory_of(work) -> float:  # noqa: ANN001
    tracemalloc.start()
    kept = work()
    size = tracemalloc.get_traced_memory()[0] / 1000
    tracemalloc.stop()
    del kept
    return size


if __name__ == "__main__":
    seconds = Histogram("x", "x", ["route"], registry=CollectorRegistry())
    needed = timeit.timeit(lambda: seconds.labels("/books").observe(0.02), number=TIMES)
    print(f"count one visit: {needed / TIMES * 1e6:.1f} µs")
    tracer = TracerProvider().get_tracer("lesson")

    def span() -> None:
        with tracer.start_as_current_span("x"):
            pass

    print(f"record one span: {timeit.timeit(span, number=TIMES) / TIMES * 1e6:.1f} µs")
    hour = an_hour()
    paths = [path for path, _ in hour]
    print(f"each path a label: {memory_of(lambda: count_paths(paths)):8.0f} kB")
    print(f"one route:         {memory_of(lambda: count_in_classes(hour)):8.0f} kB")
