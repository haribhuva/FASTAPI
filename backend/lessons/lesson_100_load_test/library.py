"""A full library in PostgreSQL, the real app in front of it, and mixed visitors."""

import asyncio
import http.client
import json
import os
import random
import subprocess
import sys
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path

from sqlalchemy import Engine, make_url, text

from app.load_test import Report, Visit, send_visitors
from app.login import COOKIE, fingerprint
from app.migrate import upgrade
from app.practice_database import practice_database
from app.settings import get_settings

BACKEND = Path(__file__).parents[2]
PORT = 8800
ADDRESS = f"http://127.0.0.1:{PORT}"
# A corner of Redis that the app itself does not use.
REDIS_CORNER = "/9"

SMALL = {"books": 3, "members": 10, "reviews": 9}
LARGE = {"books": 100_000, "members": 20_000, "reviews": 150_000}

# Starts the same app, but with a million places. Only for this lesson.
WITHOUT_DOOR = """
import uvicorn
from app import database
database.MOST_INSIDE = 1_000_000
uvicorn.main()
"""

# The database makes the rows itself. That is much quicker than sending them.
FILL = """
INSERT INTO books (title, author, pages, copies, about)
SELECT w || ' and the ' || v || ' ' || n, 'Author ' || n % 5000, 100 + n % 700, 3, ''
FROM generate_series(1, :books) n,
 LATERAL (SELECT (ARRAY['Dune','Sea','Night','Winter','Garden','River'])[1 + n % 6] w,
          (ARRAY['King','Whale','Clock','Forest','Letter'])[1 + n / 6 % 5] v);
INSERT INTO members (name, email)
SELECT 'Member ' || n, 'm' || n || '@example.com' FROM generate_series(1, :members) n;
INSERT INTO reviews (book_id, member_id, stars, comment)
SELECT 1 + n % :books, 1 + (n / :books * 7919 + n) % :members, 1 + (n * 7) % 5, 'Good'
FROM generate_series(1, :reviews) n ON CONFLICT DO NOTHING;
"""


def token(member: int) -> str:
    return f"practice-ticket-{member}"


def fill(engine: Engine, sizes: dict[str, int]) -> None:
    """Fill the shelves, and log in up to 200 members. Member 1 is a librarian."""
    ends = datetime.now(UTC) + timedelta(hours=1)
    people = range(1, min(200, sizes["members"]) + 1)
    with engine.begin() as connection:
        for command in FILL.split(";\n"):
            if command.strip():
                connection.execute(text(command), sizes)
        connection.execute(text("UPDATE members SET is_librarian = true WHERE id = 1"))
        connection.execute(
            text("INSERT INTO login_sessions VALUES (:mark, :member, :ends)"),
            [
                {"mark": fingerprint(token(one)), "member": one, "ends": ends}
                for one in people
            ],
        )
    with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as line:
        line.execute(text("VACUUM ANALYZE"))


def wait_until_ready(app: subprocess.Popen[bytes]) -> None:
    for _ in range(200):
        try:
            line = http.client.HTTPConnection("127.0.0.1", PORT, timeout=2)
            line.request("GET", "/health/ready")
            if line.getresponse().status == 200:
                return
        except OSError:
            pass
        if app.poll() is not None:
            break
        time.sleep(0.1)
    raise RuntimeError("the app did not start")


@contextmanager
def running_app(
    engine: Engine, processes: int = 1, door: bool = True
) -> Iterator[None]:
    """The real Smart Library, as a program of its own. No limit for one address.

    Without a door, everybody may come in at once, as before this lesson.
    """
    url = engine.url.set(password=None).render_as_string()
    redis = get_settings().redis_url
    environment = os.environ | {
        "LIBRARY_DATABASE_URL": url,
        "LIBRARY_BURST_OF_REQUESTS": "100000000",
        "LIBRARY_REDIS_URL": (
            make_url(redis).set(database=None).render_as_string(False).rstrip("/")
            + REDIS_CORNER
            if redis
            else ""
        ),
        "LIBRARY_AI_PROVIDER": "fake",
        "LIBRARY_AI_MEANING": "fake",
        "LIBRARY_LOG_FORMAT": "json",
        "LIBRARY_METRICS_PORT": "0",
    }
    options = [
        *("app.main:app", "--port", str(PORT), "--workers", str(processes)),
        *("--no-access-log", "--no-proxy-headers", "--timeout-graceful-shutdown", "3"),
    ]
    start = ["-m", "uvicorn"] if door else ["-c", WITHOUT_DOOR]
    app = subprocess.Popen(
        [sys.executable, *start, *options],
        cwd=BACKEND,
        env=environment,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        wait_until_ready(app)
        yield
    finally:
        app.terminate()
        try:
            app.wait(8)
        except subprocess.TimeoutExpired:  # it stands still, and hears nothing
            app.kill()
            app.wait()


@contextmanager
def practice_library(sizes: dict[str, int]) -> Iterator[Engine]:
    with practice_database() as engine:
        upgrade(engine)
        fill(engine, sizes)
        yield engine


def mixed_visitors(sizes: dict[str, int], seed: int = 100) -> Callable[[], Visit]:
    """An ordinary day. Most people look, some search, and a few borrow."""
    dice = random.Random(seed)

    def choose() -> Visit:
        book = dice.randint(1, sizes["books"])
        member = dice.randint(1, min(200, sizes["members"]))
        mine = f"{COOKIE}={token(member)}"
        loan = json.dumps({"book_id": book, "member_id": member})
        visits = [
            Visit("list", f"/books?after={book - 1}"),
            Visit("search", f"/books?word={dice.choice(WORDS)}"),
            Visit("book", f"/books/{book}"),
            Visit("reviews", f"/books/{book}/reviews"),
            Visit("best", "/books/best"),
            Visit("my loans", "/loans", cookie=mine),
            Visit("borrow", "/loans", "POST", loan, mine),
        ]
        return dice.choices(visits, weights=[25, 15, 25, 10, 10, 10, 5])[0]

    return choose


# The first ones are in thousands of titles, and the last ones in few or none.
WORDS = ["whale", "winter", "King%20123", "99999", "Tolstoy"]


def warm_up() -> None:
    """The first visits are always slow: open connections, fill the memory."""
    asyncio.run(send_visitors(ADDRESS, mixed_visitors(SMALL), 20, 2))


def try_speed(sizes: dict[str, int], speed: float, seconds: float) -> Report:
    return asyncio.run(send_visitors(ADDRESS, mixed_visitors(sizes), speed, seconds))
