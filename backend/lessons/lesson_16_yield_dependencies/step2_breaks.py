"""Step 2: DO NOT USE IN PRODUCTION. After an error, the key never comes back."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException

app = FastAPI(title="Lost keys")

FREE_KEYS = ["key A", "key B"]


def get_key() -> Iterator[str]:
    if not FREE_KEYS:
        raise HTTPException(status_code=503, detail="No key is free")
    key = FREE_KEYS.pop()
    yield key
    # The mistake: if the request fails, Python never reaches this line.
    FREE_KEYS.append(key)


Key = Annotated[str, Depends(get_key)]


@app.get("/room/{seat}")
def visit_room(seat: int, key: Key) -> dict[str, str]:
    if seat > 20:
        raise HTTPException(status_code=404, detail="There are only 20 seats")
    return {"message": f"Seat {seat} is yours, with {key}"}
