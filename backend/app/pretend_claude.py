"""A pretend server that speaks like the Claude API, for tests and lessons.

So the real SDK and our ClaudeModel can be tried without a key and without money. It
knows only what we use. It is no proof that the real service behaves the same.
"""

import json
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any


class Server(ThreadingHTTPServer):
    daemon_threads = True
    # Python lets only 5 visitors wait at the door. Sometimes 60 come at once.
    request_queue_size = 128


class PretendClaude:
    """Set what it should do. Afterwards, look at what it was asked."""

    def __init__(self) -> None:
        self.asked: list[dict[str, Any]] = []
        self.statuses: list[int] = []  # for the next requests, 200 when it is empty
        self.seconds = 0.0  # before the answer
        self.seconds_per_piece = 0.0
        self.content: list[dict[str, Any]] = [{"type": "text", "text": "Dune [1]"}]
        self.stop_reason = "end_turn"
        self.pieces_sent = 0
        self.address = ""

    def message(self, content: list[dict[str, Any]]) -> dict[str, Any]:
        return {
            "id": "msg_1",
            "type": "message",
            "role": "assistant",
            "model": "claude-opus-5-6",
            "content": content,
            "stop_reason": self.stop_reason,
            "stop_sequence": None,
            "usage": {"input_tokens": 100, "output_tokens": 20},
        }

    def events(self) -> Iterator[dict[str, Any]]:
        yield {"type": "message_start", "message": self.message([])}
        start = {"type": "text", "text": ""}
        yield {"type": "content_block_start", "index": 0, "content_block": start}
        for word in self.content[0]["text"].split(" "):
            delta = {"type": "text_delta", "text": word + " "}
            yield {"type": "content_block_delta", "index": 0, "delta": delta}
            self.pieces_sent += 1
            time.sleep(self.seconds_per_piece)
        yield {"type": "content_block_stop", "index": 0}
        delta = {"stop_reason": self.stop_reason, "stop_sequence": None}
        yield {"type": "message_delta", "delta": delta, "usage": {"output_tokens": 20}}
        yield {"type": "message_stop"}


@contextmanager
def pretend_claude() -> Iterator[PretendClaude]:
    """Lend the server, and stop it at the end."""
    pretend = PretendClaude()

    class Door(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            length = int(self.headers["Content-Length"])
            body = json.loads(self.rfile.read(length))
            pretend.asked.append(body)
            time.sleep(pretend.seconds)
            status = pretend.statuses.pop(0) if pretend.statuses else 200
            try:
                if status != 200:
                    error = {"type": "api_error", "message": "not now"}
                    self.send_all(status, {"type": "error", "error": error})
                elif body.get("stream"):
                    self.send_pieces()
                else:
                    # It thinks just as long, but it says nothing before the end.
                    words = len(str(pretend.content[0].get("text", "")).split())
                    time.sleep(words * pretend.seconds_per_piece)
                    self.send_all(200, pretend.message(pretend.content))
            except ConnectionError:
                pass  # the visitor has left

        def send_all(self, status: int, answer: dict[str, Any]) -> None:
            text = json.dumps(answer).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(text)))
            self.end_headers()
            self.wfile.write(text)

        def send_pieces(self) -> None:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            for event in pretend.events():
                text = f"event: {event['type']}\ndata: {json.dumps(event)}\n\n"
                self.wfile.write(text.encode())
                self.wfile.flush()

        def log_message(self, format: str, *args: object) -> None:
            pass

    server = Server(("127.0.0.1", 0), Door)
    pretend.address = f"http://127.0.0.1:{server.server_port}"
    thread = threading.Thread(target=server.serve_forever)
    thread.start()
    try:
        yield pretend
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
