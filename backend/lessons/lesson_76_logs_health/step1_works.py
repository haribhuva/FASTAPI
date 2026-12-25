"""Step 1: a line for people, and a simple question: are you there?"""

from lessons.lesson_76_logs_health.library import VISITS, Copy, Visit


def line(visit: Visit) -> str:
    request, method, path, status, needed = visit
    return f"INFO [{request}] {method} {path} {status} {needed} ms"


def health(copy: Copy) -> bool:
    """Whoever can answer is healthy."""
    return True


if __name__ == "__main__":
    for visit in VISITS:
        print(line(visit))
