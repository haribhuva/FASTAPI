"""When does the first word come? And what if the visitor leaves?"""

import time

import httpx2

from lessons.lesson_88_streaming_ai.library import running

QUESTION = {"question": "Tell me a long story"}


def first_and_last(address: str) -> tuple[float, float]:
    start = time.perf_counter()
    first = 0.0
    with httpx2.stream("GET", address, params=QUESTION, timeout=30) as answer:
        for _ in answer.iter_bytes():
            first = first or time.perf_counter() - start
    return first, time.perf_counter() - start


def words_after_leaving(step: str) -> int:
    """The visitor leaves after the first words. How much is written for nobody?"""
    with running(step) as (address, claude):
        with httpx2.stream("GET", f"{address}/ask", params=QUESTION) as answer:
            next(answer.iter_bytes())
        time.sleep(4)
        return claude.pieces_sent


if __name__ == "__main__":
    with running("step2_breaks") as (address, _):
        for path in ("whole", "ask"):
            first, last = first_and_last(f"{address}/{path}")
            print(f"/{path}: first byte after {first:.2f} s, last after {last:.2f} s")
    print("words written for nobody:", words_after_leaving("step3_better"), "of 100")
