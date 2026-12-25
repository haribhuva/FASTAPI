"""Step 3: a fuse for the helper, and a polite stop for the app."""

import signal
import time

from app.breaker import Breaker
from lessons.lesson_75_breaker.library import RunningApp, SilentHelper


def recommend(helper: SilentHelper, breaker: Breaker) -> str:
    if not breaker.may_ask():
        return "our own list"
    try:
        answer = helper.ask()
    except TimeoutError:
        breaker.failed()
        return "our own list"
    breaker.worked()
    return answer


if __name__ == "__main__":
    helper, breaker = SilentHelper(), Breaker(failures=5, rest=0.5)
    start = time.perf_counter()
    for _ in range(100):
        recommend(helper, breaker)
    print(f"100 visits: {time.perf_counter() - start:.2f} s of waiting")
    print("questions to a helper that does not answer:", helper.asked)
    helper.well = True
    print("the helper is well:    ", recommend(helper, breaker))
    time.sleep(0.5)
    print("half a second later:   ", recommend(helper, breaker))

    app = RunningApp("step1_works", port=8776)
    answer, needed = app.stop_during_a_visit(signal.SIGTERM)
    print(f"a polite stop: {answer}, and the app ended after {needed:.1f} s")
    print("a new visitor:", app.ask("/"))
