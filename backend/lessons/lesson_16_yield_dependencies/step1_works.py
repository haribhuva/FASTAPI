"""Step 1: take a key before the request, and give it back afterwards."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, FastAPI

app = FastAPI(title="Reading room")

FREE_KEYS = ["key A", "key B"]


def get_key() -> Iterator[str]:
    key = FREE_KEYS.pop()
    print(f"take {key}")
    yield key
    FREE_KEYS.append(key)
    print(f"give back {key}")


@app.get("/room")
def visit_room(key: Annotated[str, Depends(get_key)]) -> dict[str, str]:
    print(f"use {key}")
    return {"message": f"You opened the room with {key}"}
