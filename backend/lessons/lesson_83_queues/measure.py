"""How much do more workers help? And what does a call over the network cost?"""

import http.client
import json
import statistics
import threading
import time
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from app import jobs
from lessons.lesson_83_queues.library import LetterBox, practice_jobs, work_until_empty

LETTERS = 80


def member_name(member_id: int) -> str:
    return {7: "Asha"}[member_id]


class MemberService(BaseHTTPRequestHandler):
    """The same function, but as a service of its own."""

    protocol_version = "HTTP/1.1"

    def do_GET(self) -> None:
        body = json.dumps(member_name(int(self.path[1:]))).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_: object) -> None:
        pass


def typical_time(call: Callable[[], object]) -> float:
    """The median of 1000 calls, in milliseconds."""
    times = []
    for _ in range(1_000):
        start = time.perf_counter()
        call()
        times.append(time.perf_counter() - start)
    return statistics.median(times) * 1000


def compare_calls() -> tuple[float, float]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), MemberService)
    threading.Thread(target=server.serve_forever).start()

    def over_the_network() -> str:
        line = http.client.HTTPConnection("127.0.0.1", server.server_port)
        line.request("GET", "/7")
        name = json.loads(line.getresponse().read())
        line.close()
        return name

    try:
        return typical_time(lambda: member_name(7)), typical_time(over_the_network)
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    for workers in (1, 2, 4, 8):
        box = LetterBox(0.05)
        jobs.KINDS["letter"] = box.send
        with practice_jobs(LETTERS) as new_session:
            seconds = work_until_empty(lambda: jobs.work_once(new_session), workers)
        print(f"{workers} workers: {LETTERS / seconds:.0f} letters each second")
    function, network = compare_calls()
    print(f"a function: {function:.5f} ms, the same as a service: {network:.2f} ms")
