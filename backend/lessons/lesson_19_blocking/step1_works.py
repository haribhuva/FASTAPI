"""Step 1: a slow page that waits politely, and a quick page beside it."""

import asyncio

from fastapi import FastAPI

app = FastAPI(title="Polite waiting")


@app.get("/slow")
async def slow() -> dict[str, str]:
    """Wait two seconds, as if another service were slow."""
    await asyncio.sleep(2)
    return {"message": "At last"}


@app.get("/quick")
async def quick() -> dict[str, str]:
    return {"message": "Here you are"}
