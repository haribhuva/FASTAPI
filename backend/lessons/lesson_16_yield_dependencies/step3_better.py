"""Step 3: the key comes back after every request, good or bad."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException

app = FastAPI(title="Safe keys")

FREE_KEYS = ["key A", "key B"]


def get_key() -> Iterator[str]:
    """Lend a key for one request."""
    if not FREE_KEYS:
        raise HTTPException(status_code=503, detail="No key is free")
    key = FREE_KEYS.pop()
    try:
        yield key
    finally:
        FREE_KEYS.append(key)
        print(f"{key} is back")


Key = Annotated[str, Depends(get_key)]


@app.get("/room/{seat}")
def visit_room(seat: int, key: Key) -> dict[str, str]:
    if seat > 20:
        raise HTTPException(status_code=404, detail="There are only 20 seats")
    if seat == 13:
        raise RuntimeError("somebody forgot to write this part")
    return {"message": f"Seat {seat} is yours, with {key}"}
