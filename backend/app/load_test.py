"""Send visitors to the app at a fixed speed, and write down how long they wait.

Only for your own app (lesson 100). Start the app in one window, and in another one:

    uv run python -m app.load_test --visits-per-second 50 --seconds 20

The app limits each address (lesson 52). For a test, start it with
LIBRARY_BURST_OF_REQUESTS=1000000, and never leave it like this.
"""

import argparse
import asyncio
import math
import random
import time
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from urllib.parse import urlsplit

# A test is an attack if the app is not yours. So only this computer is allowed.
OURS = {"127.0.0.1", "localhost"}
PATIENCE = 10.0  # seconds. Real visitors have left long before


@dataclass(frozen=True)
class Visit:
    name: str  # all visits with this name are counted together
    path: str
    method: str = "GET"
    body: str = ""
    cookie: str = ""


@dataclass
class Report:
    """What the visitors have seen."""

    wanted: float  # visits for each second that we tried
    seconds: float = 0.0
    waited: dict[str, list[float]] = field(default_factory=dict)  # in milliseconds
    results: Counter[str] = field(default_factory=Counter)

    @property
    def all_waited(self) -> list[float]:
        return [one for times in self.waited.values() for one in times]

    @property
    def failed(self) -> float:
        """The share of visits that got no good answer."""
        good = self.results["good"]
        return 1 - good / max(1, self.results.total())

    @property
    def served(self) -> float:
        return self.results["good"] / self.seconds if self.seconds else 0.0


def percentile(times: Sequence[float], percent: float) -> float:
    in_order = sorted(times)
    return in_order[math.ceil(len(in_order) * percent / 100) - 1]


class Lines:
    """Open lines to the app. A visitor takes a free one, or opens a new one."""

    def __init__(self, address: str) -> None:
        parts = urlsplit(address)
        if parts.scheme != "http" or parts.hostname not in OURS:
            raise ValueError("Only your own app, on this computer: http://127.0.0.1")
        self.host, self.port = parts.hostname, parts.port or 80
        self.free: list[tuple[asyncio.StreamReader, asyncio.StreamWriter]] = []

    async def ask(self, visit: Visit) -> int:
        line = self.free.pop() if self.free else None
        reader, writer = line or await asyncio.open_connection(self.host, self.port)
        try:
            cookie = f"Cookie: {visit.cookie}\r\n" if visit.cookie else ""
            writer.write(
                f"{visit.method} {visit.path} HTTP/1.1\r\n"
                f"Host: {self.host}\r\n{cookie}"
                f"Content-Type: application/json\r\n"
                f"Content-Length: {len(visit.body.encode())}\r\n\r\n"
                f"{visit.body}".encode()
            )
            head = (await reader.readuntil(b"\r\n\r\n")).decode("latin-1").lower()
            size = [one for one in head.split("\r\n") if one[:15] == "content-length:"]
            await reader.readexactly(int(size[0][15:]) if size else 0)
        except BaseException:
            writer.close()
            raise
        if "\r\nconnection: close" in head:
            writer.close()
        else:
            self.free.append((reader, writer))
        return int(head.split(" ", 2)[1])

    def close(self) -> None:
        for _, writer in self.free:
            writer.close()


async def send_visitors(
    address: str, choose: Callable[[], Visit], each_second: float, seconds: float
) -> Report:
    """Each visitor comes at a fixed time, also if the app is standing still.

    And we count from this time. Otherwise the test would leave out the bad moments
    (lesson 70).
    """
    lines, report = Lines(address), Report(each_second)
    start = time.perf_counter() + 0.1

    async def visitor(comes_at: float) -> None:
        await asyncio.sleep(comes_at - time.perf_counter())
        visit = choose()
        try:
            async with asyncio.timeout(PATIENCE):
                status = await lines.ask(visit)
            # "No copy left" is a good answer. "Slow down" and "I am broken" are not.
            result = str(status) if status >= 500 or status == 429 else "good"
        except TimeoutError:
            result = "too slow"
        except OSError, asyncio.IncompleteReadError:
            result = "no answer"
        report.results[result] += 1
        waited = (time.perf_counter() - comes_at) * 1000
        report.waited.setdefault(visit.name, []).append(waited)

    async with asyncio.TaskGroup() as crowd:
        for number in range(int(each_second * seconds)):
            crowd.create_task(visitor(start + number / each_second))
    report.seconds = time.perf_counter() - start
    lines.close()
    return report


def show(report: Report) -> None:
    print(f"{report.wanted:.0f} came each second, {report.served:.0f} were served")
    print(f"results: {dict(report.results)}")
    print(f"{'':12} {'count':>6} {'p50':>8} {'p95':>8} {'p99':>8} {'max':>8}  ms")
    rows = sorted(report.waited.items()) + [("all", report.all_waited)]
    for name, times in rows:
        marks = [*(percentile(times, one) for one in (50, 95, 99)), max(times)]
        numbers = " ".join(f"{one:8.1f}" for one in marks)
        print(f"{name:12} {len(times):6} {numbers}")


def reading_visitors(books: int) -> Callable[[], Visit]:
    """Visitors who only look. So this test changes nothing."""
    dice = random.Random(100)

    def choose() -> Visit:
        number = dice.randint(1, books)
        visits = [
            Visit("list", f"/books?after={number - 1}"),
            Visit("book", f"/books/{number}"),
            Visit("best", "/books/best"),
        ]
        return dice.choices(visits, weights=[4, 4, 2])[0]

    return choose


def main() -> None:
    parser = argparse.ArgumentParser(description="A load test for your own app")
    parser.add_argument("--address", default="http://127.0.0.1:8000")
    parser.add_argument("--visits-per-second", type=float, default=20)
    parser.add_argument("--seconds", type=float, default=10)
    parser.add_argument("--books", type=int, default=3, help="the highest book number")
    wanted = parser.parse_args()
    choose = reading_visitors(wanted.books)
    speed, seconds = wanted.visits_per_second, wanted.seconds
    show(asyncio.run(send_visitors(wanted.address, choose, speed, seconds)))


if __name__ == "__main__":
    main()
