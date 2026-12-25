"""A helper that says nothing, and an app that runs in a process of its own."""

import http.client
import subprocess
import sys
import threading
import time
from pathlib import Path

BACKEND = Path(__file__).parents[2]
PATIENCE = 0.05


class SilentHelper:
    """It never answers. Whoever asks waits until their patience ends."""

    def __init__(self) -> None:
        self.asked = 0
        self.well = False

    def ask(self) -> str:
        self.asked += 1
        if self.well:
            return "here is your answer"
        time.sleep(PATIENCE)
        raise TimeoutError


class RunningApp:
    """Start one of the apps of this lesson as Uvicorn would start it."""

    def __init__(self, step: str, port: int, *options: str) -> None:
        self.port = port
        command = [sys.executable, "-m", "uvicorn", f"lessons.lesson_75_breaker.{step}"]
        quiet = ["--port", str(port), "--log-level", "critical"]
        self.process = subprocess.Popen(
            [*command[:-1], command[-1] + ":app", *quiet, *options], cwd=BACKEND
        )
        for _ in range(100):
            if self.ask("/") == "200":
                return
            time.sleep(0.1)
        raise RuntimeError("the app did not start")

    def ask(self, path: str) -> str:
        """Return the status, or the name of the error."""
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        try:
            connection.request("GET", path)
            response = connection.getresponse()
            response.read()
            return str(response.status)
        except (OSError, http.client.HTTPException) as error:
            return type(error).__name__
        finally:
            connection.close()

    def stop_during_a_visit(self, signal: int) -> tuple[str, float]:
        """Somebody asks for /slow. Meanwhile, the app is told to stop."""
        answers: list[str] = []
        visitor = threading.Thread(target=lambda: answers.append(self.ask("/slow")))
        visitor.start()
        time.sleep(0.3)
        start = time.perf_counter()
        self.process.send_signal(signal)
        self.process.wait()
        needed = time.perf_counter() - start
        visitor.join()
        return answers[0], needed
