"""Compare a new connection for each request with one connection for all."""

import statistics
import threading
import time
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer

REQUESTS = 500
ROUNDS = 5


class FrontDesk(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"  # Allows one connection to be used again.
    # Without this, small answers can be held back, which would hide what we measure.
    disable_nagle_algorithm = True

    def do_GET(self) -> None:
        self.send_response(200)
        self.send_header("Content-Length", "4")
        self.end_headers()
        self.wfile.write(b"Dune")

    def log_message(self, *args: object) -> None:
        pass


def new_connection_each_time(port: int) -> None:
    for _ in range(REQUESTS):
        client = HTTPConnection("127.0.0.1", port, timeout=5)
        client.request("GET", "/")
        client.getresponse().read()
        client.close()


def one_connection(port: int) -> None:
    client = HTTPConnection("127.0.0.1", port, timeout=5)
    for _ in range(REQUESTS):
        client.request("GET", "/")
        client.getresponse().read()
    client.close()


# This simple server starts no new threads, so we measure only the connections.
with HTTPServer(("127.0.0.1", 0), FrontDesk) as server:
    threading.Thread(target=server.serve_forever).start()
    for name, work in [
        ("New connection each time", new_connection_each_time),
        ("One connection for all", one_connection),
    ]:
        times = []
        for _ in range(ROUNDS):
            start = time.perf_counter()
            work(server.server_port)
            times.append((time.perf_counter() - start) / REQUESTS * 1000)
        print(f"{name:25} {statistics.median(times):.3f} ms per request")
    server.shutdown()
