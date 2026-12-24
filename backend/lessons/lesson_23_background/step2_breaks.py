"""Step 2: DO NOT USE IN PRODUCTION. Important work that can disappear.

Run this file directly. It starts its own server, and stops it like a crash.
"""

import subprocess
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen

from fastapi import BackgroundTasks, FastAPI

PORT = 8769
app = FastAPI(title="Lost letters")


def send_letter(name: str) -> None:
    time.sleep(2)
    if name == "Ravi":
        raise ConnectionError("the mail service does not answer")
    print(f"letter sent to {name}", flush=True)


@app.post("/members/{name}", status_code=201)
def join(name: str, tasks: BackgroundTasks) -> dict[str, str]:
    # The mistake: the only note about this work is in memory.
    tasks.add_task(send_letter, name)
    return {"message": f"Welcome, {name}. A letter is on its way"}


def ask(name: str) -> None:
    address = f"http://127.0.0.1:{PORT}/members/{name}"
    with urlopen(Request(address, method="POST"), timeout=10) as response:
        print(response.status, response.read().decode())


if __name__ == "__main__":
    command = [sys.executable, "-m", "uvicorn", "--port", str(PORT)]
    command += ["--log-level", "critical"]
    command += ["lessons.lesson_23_background.step2_breaks:app"]
    server = subprocess.Popen(command, cwd=Path(__file__).parents[2])
    try:
        time.sleep(3)
        ask("Asha")
        ask("Ravi")
        time.sleep(3)
        ask("Mina")
        time.sleep(0.5)
    finally:
        server.kill()  # like a crash: nobody can finish anything
        server.wait()
    print("The server is gone. Who got a letter?")
