"""A slow pretend provider, and an app that runs as a program of its own."""

import os
import socket
import subprocess
import sys
import time
from collections.abc import Iterator
from contextlib import contextmanager
from functools import partial

import httpx2

from app.llm import CarefulModel, ClaudeModel, Prompt
from app.once import once
from app.pretend_claude import PretendClaude, pretend_claude

TEXT = " ".join(f"word{number}" for number in range(100))
PER_WORD = 0.03


@once
def get_model() -> CarefulModel:
    address = os.environ["PRETEND_ADDRESS"]
    return CarefulModel(ClaudeModel("claude-opus-5-6", "not-a-real-key", address))


def make_prompt(question: str) -> Prompt:
    return Prompt("Be kind.", [{"role": "user", "content": question}])


@contextmanager
def running(step: str) -> Iterator[tuple[str, PretendClaude]]:
    """Lend the address of the app, and the pretend provider behind it."""
    with pretend_claude() as claude, socket.socket() as line:
        claude.content = [{"type": "text", "text": TEXT}]
        claude.seconds_per_piece = PER_WORD
        line.bind(("127.0.0.1", 0))
        port = line.getsockname()[1]
        line.close()
        app = f"lessons.lesson_88_streaming_ai.{step}:app"
        command = [sys.executable, "-m", "uvicorn", app, "--port", str(port)]
        server = subprocess.Popen(
            [*command, "--log-level", "error"],
            env=os.environ | {"PRETEND_ADDRESS": claude.address},
        )
        address = f"http://127.0.0.1:{port}"
        hello = partial(httpx2.get, f"{address}/docs")
        try:
            for _ in range(400):
                try:
                    hello()
                    break
                except httpx2.TransportError:
                    time.sleep(0.1)
            yield address, claude
        finally:
            server.terminate()
            server.wait()
