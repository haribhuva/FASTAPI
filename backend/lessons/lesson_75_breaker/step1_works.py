"""Step 1: a time limit protects one visitor."""

import time

from fastapi import FastAPI

from lessons.lesson_75_breaker.library import SilentHelper

app = FastAPI()


@app.get("/")
def welcome() -> str:
    return "hello"


@app.get("/slow")
def slow() -> str:
    """This visit needs a second."""
    time.sleep(1)
    return "done"


def recommend(helper: SilentHelper) -> str:
    """The page is better with the helper, but it is also possible without."""
    try:
        return helper.ask()
    except TimeoutError:
        return "our own list"


if __name__ == "__main__":
    start = time.perf_counter()
    print(recommend(SilentHelper()))
    print(f"after {(time.perf_counter() - start) * 1000:.0f} ms")
