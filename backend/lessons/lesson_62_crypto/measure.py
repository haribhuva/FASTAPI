"""What does encryption cost?

Run: uv run python -m lessons.lesson_62_crypto.measure
"""

import time

from lessons.lesson_62_crypto.step3_better import protect, reveal

if __name__ == "__main__":
    for name, text in (
        ("a telephone number", "+91 98765 43210"),
        ("1 MB", "a" * 10**6),
    ):
        times = 10_000 if len(text) < 100 else 50
        hidden = protect(text)
        for job, value in ((protect, text), (reveal, hidden)):
            start = time.perf_counter()
            for _ in range(times):
                job(value)
            each = (time.perf_counter() - start) / times * 1e6
            print(f"{name:18} {job.__name__:7} {each:7.0f} µs")
        print(f"{'':18} {len(text)} letters become {len(hidden)}")
