"""Step 1: answer at once, and send the letter afterwards."""

import time

from fastapi import BackgroundTasks, FastAPI

app = FastAPI(title="Letters")


def send_letter(name: str) -> None:
    """Pretend to send a letter. It takes three seconds."""
    time.sleep(3)
    print(f"letter sent to {name}")


@app.post("/slow/{name}")
def join_and_wait(name: str) -> dict[str, str]:
    send_letter(name)
    return {"message": f"Welcome, {name}"}


@app.post("/quick/{name}")
def join(name: str, tasks: BackgroundTasks) -> dict[str, str]:
    tasks.add_task(send_letter, name)
    return {"message": f"Welcome, {name}"}
