"""Look at your own server from outside, as a stranger does (lesson 102).

Run it on your own computer, and not on the server:

    python deploy/check_server.py library.example

It needs only Python. It changes nothing. Use it only for a server that is yours.
"""

import argparse
import http.client
import socket
import ssl
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass, field

# Doors that only our own programs may use. Outside, they must be closed.
INSIDE_ONLY = {
    5432: "PostgreSQL",
    5433: "PostgreSQL",
    6379: "Redis",
    6380: "Redis",
    8000: "the app without HTTPS",
    9100: "the metrics",
}
FEWEST_DAYS = 14  # Caddy renews much earlier. Fewer days mean that it does not work


@dataclass
class Server:
    name: str
    http_port: int = 80
    https_port: int = 443
    address: str = ""  # if the name does not lead to the server yet
    trust: str | None = None  # a certificate file, only for tests
    secret_doors: dict[int, str] = field(default_factory=lambda: dict(INSIDE_ONLY))

    def connect(self, port: int, seconds: float = 5) -> socket.socket:
        return socket.create_connection((self.address or self.name, port), seconds)

    def ask(self, path: str, encrypted: bool = True) -> http.client.HTTPResponse:
        port = self.https_port if encrypted else self.http_port
        line = self.connect(port)
        try:
            if encrypted:
                rules = ssl.create_default_context(cafile=self.trust)
                line = rules.wrap_socket(line, server_hostname=self.name)
            request = f"GET {path} HTTP/1.1\r\nHost: {self.name}\r\n"
            line.sendall(f"{request}Connection: close\r\n\r\n".encode())
            answer = http.client.HTTPResponse(line)
            answer.begin()
            answer.read()
            return answer
        finally:
            line.close()


Problem = str | None  # None means: this is fine


def only_https(server: Server) -> Problem:
    answer = server.ask("/books", encrypted=False)
    target = answer.getheader("Location", "")
    if answer.status in {301, 307, 308} and target.startswith("https://"):
        return None
    return f"http answers {answer.status}, and does not lead to https"


def certificate(server: Server) -> Problem:
    rules = ssl.create_default_context(cafile=server.trust)
    with (
        server.connect(server.https_port) as line,
        rules.wrap_socket(line, server_hostname=server.name) as encrypted,
    ):
        facts = encrypted.getpeercert()
    if not facts:
        return "it shows no certificate"
    ends = ssl.cert_time_to_seconds(str(facts["notAfter"]))
    days = (ends - time.time()) / 86_400
    # Caddy's own certificates for tests are good for only 12 hours.
    if days < FEWEST_DAYS and server.trust is None:
        return f"the certificate ends in {days:.0f} days"
    return None


def app_answers(server: Server) -> Problem:
    status = server.ask("/books").status
    return None if status == 200 else f"/books answers {status}"


def careful_headers(server: Server) -> Problem:
    answer = server.ask("/books")
    wanted = ("Strict-Transport-Security", "X-Content-Type-Options")
    missing = [name for name in wanted if not answer.getheader(name)]
    return f"missing headers: {', '.join(missing)}" if missing else None


def private_pages(server: Server) -> Problem:
    paths = ("/docs", "/openapi.json", "/health/ready", "/health/live", "/metrics")
    open_ones = [path for path in paths if server.ask(path).status != 404]
    return f"everybody can see: {', '.join(open_ones)}" if open_ones else None


def closed_doors(server: Server) -> Problem:
    open_ones = []
    for port, name in server.secret_doors.items():
        try:
            server.connect(port, seconds=2).close()
            open_ones.append(f"{port} ({name})")
        except OSError:
            continue
    return f"open doors: {', '.join(open_ones)}" if open_ones else None


CHECKS: dict[str, Callable[[Server], Problem]] = {
    "http leads to https": only_https,
    "the certificate is good": certificate,
    "the app answers": app_answers,
    "the headers are there": careful_headers,
    "private pages are hidden": private_pages,
    "inner doors are closed": closed_doors,
}


def check(server: Server) -> dict[str, Problem]:
    """Run all checks, also if one of them fails."""
    results: dict[str, Problem] = {}
    for name, one in CHECKS.items():
        try:
            results[name] = one(server)
        except ssl.SSLCertVerificationError as error:
            results[name] = f"the certificate is not good: {error.verify_message}"
        except ssl.SSLError:
            results[name] = "nobody speaks https at this door"
        except (OSError, http.client.HTTPException) as error:
            results[name] = f"{type(error).__name__}: {error}"
    return results


def show(results: dict[str, Problem]) -> int:
    """Print the results. Return 1 if there is a problem, and otherwise 0."""
    for name, problem in results.items():
        print(f"{'good ' if problem is None else 'WRONG'} {name}", end="")
        print("" if problem is None else f": {problem}")
    return int(any(results.values()))


def main() -> None:
    parser = argparse.ArgumentParser(description="Look at your own server from outside")
    parser.add_argument("name", help="the name of the website, such as library.example")
    parser.add_argument("--address", default="", help="if the name does not work yet")
    parser.add_argument("--http-port", type=int, default=80)
    parser.add_argument("--https-port", type=int, default=443)
    parser.add_argument("--trust", help="a certificate file, for a test at home")
    wanted = parser.parse_args()
    server = Server(
        wanted.name,
        wanted.http_port,
        wanted.https_port,
        wanted.address,
        wanted.trust,
    )
    sys.exit(show(check(server)))


if __name__ == "__main__":
    main()
