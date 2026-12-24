"""Step 2: DO NOT USE IN PRODUCTION. Three ways to misuse helper threads."""

import time

from fastapi import FastAPI

app = FastAPI(title="Too few hands")

COPIES = {"left": 1}


@app.get("/slow")
def slow() -> dict[str, str]:
    # The mistake: every visitor of this page keeps one of the 40 helper threads.
    time.sleep(1)
    return {"message": "At last"}


@app.get("/quick")
def quick() -> dict[str, str]:
    return {"message": "Here you are"}


def add_up(limit: int) -> int:
    total = 0
    for number in range(limit):
        total += number
    return total


@app.get("/count")
def count() -> dict[str, int]:
    # The mistake: this is work, not waiting. Threads do not share out work.
    return {"total": add_up(5_000_000)}


@app.post("/borrow")
def borrow() -> dict[str, str]:
    # The mistake: two threads can both see the last copy.
    if COPIES["left"] == 0:
        return {"message": "Sorry, no copy is left"}
    time.sleep(0.01)  # a little work between looking and taking
    COPIES["left"] -= 1
    return {"message": "Enjoy your book"}
