"""Read a Dockerfile, and start an app with several workers."""

import http.client
import re
import subprocess
import sys
import time
from pathlib import Path

from fastapi import FastAPI

BACKEND = Path(__file__).parents[2]
GOOD = BACKEND / "Dockerfile"
CARELESS = Path(__file__).parent / "careless.Dockerfile"

app = FastAPI()


@app.get("/calculate")
def calculate() -> int:
    """About 10 ms of pure calculation. Only one thread of a process can do it."""
    return sum(n * n for n in range(150_000))


@app.get("/wait")
def wait() -> str:
    """50 ms of waiting, as if for a database."""
    time.sleep(0.05)
    return "done"


def instructions(dockerfile: Path) -> list[tuple[str, str]]:
    """Return pairs such as ("COPY", "app ./app"), without comments."""
    lines = [
        line for line in dockerfile.read_text().splitlines() if line.strip()[:1] != "#"
    ]
    text = re.sub(r"\\\n\s*", "", "\n".join(lines))
    pairs = (line.split(maxsplit=1) for line in text.splitlines() if line.strip())
    return [(word.upper(), rest) for word, rest in pairs]


class Workers:
    """Start the app above with some worker processes, and stop it at the end."""

    def __init__(self, number: int, port: int) -> None:
        self.port = port
        command = [
            sys.executable,
            "-m",
            "uvicorn",
            "lessons.lesson_78_docker.library:app",
        ]
        options = [
            "--port",
            str(port),
            "--workers",
            str(number),
            "--log-level",
            "error",
        ]
        self.process = subprocess.Popen([*command, *options], cwd=BACKEND)

    def __enter__(self) -> Workers:
        for _ in range(100):
            try:
                self.ask("/wait")
                time.sleep(1)  # the other workers may still be starting
                return self
            except OSError:
                time.sleep(0.1)
        raise RuntimeError("the app did not start")

    def __exit__(self, *error: object) -> None:
        self.process.terminate()
        self.process.wait()

    def ask(self, path: str) -> None:
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        connection.request("GET", path)
        assert connection.getresponse().read()
        connection.close()

    def megabytes(self) -> float:
        """The memory of all processes. What they share is divided among them."""
        family = [self.process.pid]
        for process in family:
            children = Path(f"/proc/{process}/task/{process}/children").read_text()
            family += [int(child) for child in children.split()]
        total = 0
        for process in family:
            rollup = Path(f"/proc/{process}/smaps_rollup").read_text()
            total += int(re.search(r"^Pss:\s+(\d+)", rollup, re.MULTILINE)[1])
        return total / 1000
