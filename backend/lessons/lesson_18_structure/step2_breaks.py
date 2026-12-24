"""Step 2: DO NOT USE IN PRODUCTION. Work that starts at the wrong moment."""

import time

from fastapi import FastAPI

app = FastAPI(title="Wrong moments")


def open_catalogue() -> dict[int, str]:
    """Pretend to open a large catalogue. It takes one second."""
    print("opening the catalogue ...")
    time.sleep(1)
    return {1: "Dune", 2: "Emma"}


# The mistake: this runs whenever anybody imports this file, even a test.
CATALOGUE = open_catalogue()


@app.get("/fast/{book_id}")
def show_from_shared(book_id: int) -> dict[str, str | None]:
    return {"title": CATALOGUE.get(book_id)}


@app.get("/slow/{book_id}")
def show_from_new(book_id: int) -> dict[str, str | None]:
    # The mistake: every visitor waits for a new catalogue.
    return {"title": open_catalogue().get(book_id)}
