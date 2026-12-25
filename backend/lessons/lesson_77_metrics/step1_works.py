"""Step 1: count the visits, and add up their time."""

from prometheus_client import CollectorRegistry, Counter, generate_latest

from lessons.lesson_77_metrics.library import an_hour

registry = CollectorRegistry()
visits = Counter("visits", "Number of visits", registry=registry)
seconds = Counter("visit_seconds", "Time of all visits together", registry=registry)

if __name__ == "__main__":
    for _, needed in an_hour():
        visits.inc()
        seconds.inc(needed)
    print(generate_latest(registry).decode())
    total = registry.get_sample_value("visit_seconds_total")
    number = registry.get_sample_value("visits_total")
    print(f"average: {total / number * 1000:.0f} ms")
