"""Step 3: two ways to call a slow tool that cannot wait politely."""

import time

from fastapi import FastAPI
from fastapi.concurrency import run_in_threadpool

app = FastAPI(title="No freeze")


def ask_old_service() -> str:
    """A tool that we cannot change. It blocks for two seconds."""
    time.sleep(2)
    return "At last"


@app.get("/slow")
def slow() -> dict[str, str]:
    """First way: a normal def. FastAPI uses a helper thread."""
    return {"message": ask_old_service()}


@app.get("/slow-mixed")
async def slow_mixed() -> dict[str, str]:
    """Second way: async def, and only the blocking part goes to a thread."""
    answer = await run_in_threadpool(ask_old_service)
    return {"message": answer}


@app.get("/quick")
async def quick() -> dict[str, str]:
    return {"message": "Here you are"}
