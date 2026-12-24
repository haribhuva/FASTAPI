"""Step 2: DO NOT USE IN PRODUCTION. One slow page freezes the whole library."""

import time

from fastapi import FastAPI

app = FastAPI(title="Frozen")


@app.get("/slow")
async def slow() -> dict[str, str]:
    # The mistake: time.sleep never gives the turn back to the event loop.
    time.sleep(2)
    return {"message": "At last"}


@app.get("/quick")
async def quick() -> dict[str, str]:
    return {"message": "Here you are"}
