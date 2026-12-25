"""Step 2: DO NOT USE IN PRODUCTION. Everybody waits, and a hard stop."""

import signal
import time

from lessons.lesson_75_breaker.library import RunningApp, SilentHelper
from lessons.lesson_75_breaker.step1_works import recommend

if __name__ == "__main__":
    helper = SilentHelper()
    start = time.perf_counter()
    for _ in range(100):
        recommend(helper)
    print(f"100 visits: {time.perf_counter() - start:.1f} s of waiting")
    print("questions to a helper that does not answer:", helper.asked)

    app = RunningApp("step1_works", port=8775)
    answer, _ = app.stop_during_a_visit(signal.SIGKILL)
    print("the app was killed during a visit:", answer)
