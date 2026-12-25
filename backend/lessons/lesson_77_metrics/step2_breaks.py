"""Step 2: DO NOT USE IN PRODUCTION. A label that anybody can invent."""

from prometheus_client import CollectorRegistry, Counter, generate_latest

from lessons.lesson_77_metrics.library import an_hour


def count_paths(paths: list[str]) -> CollectorRegistry:
    """The mistake: each path becomes a number of its own, for ever."""
    registry = CollectorRegistry()
    visits = Counter("visits", "Number of visits", ["path"], registry=registry)
    for path in paths:
        visits.labels(path).inc()
    return registry


if __name__ == "__main__":
    page = generate_latest(count_paths([path for path, _ in an_hour()]))
    print("lines on the page:", len(page.splitlines()))
    print("size of the page: ", len(page) // 1000, "kB")
    print("and p99? This page cannot tell us.")
