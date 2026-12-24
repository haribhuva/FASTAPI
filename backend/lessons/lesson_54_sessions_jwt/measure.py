"""What does it cost to find out who is asking?

Run: uv run python -m lessons.lesson_54_sessions_jwt.measure
"""

import time
from collections.abc import Callable

from sqlalchemy import text

from app.practice_database import practice_database
from lessons.lesson_54_sessions_jwt.library import make_jwt
from lessons.lesson_54_sessions_jwt.step3_better import who_signed

FIND = text("SELECT member_id FROM sessions WHERE fingerprint = :value")


def microseconds(job: Callable[[], object], times: int = 2_000) -> float:
    needed = []
    for _ in range(times):
        start = time.perf_counter()
        job()
        needed.append(time.perf_counter() - start)
    return sorted(needed)[times // 2] * 1_000_000


if __name__ == "__main__":
    token = make_jwt(1)
    needed = microseconds(lambda: who_signed(token))
    print(f"check a JWT: {needed:.0f} µs")
    with practice_database() as engine:
        with engine.begin() as connection:
            connection.execute(
                text(
                    "CREATE TABLE sessions AS"
                    " SELECT md5(CAST(n AS text)) AS fingerprint, n AS member_id"
                    " FROM generate_series(1, 100000) AS n"
                )
            )
            connection.execute(text("CREATE UNIQUE INDEX ON sessions (fingerprint)"))

        def find() -> None:
            with engine.connect() as connection:
                connection.execute(FIND, {"value": "c4ca4238a0b923820dcc509a6f75849b"})

        print(f"find one of 100,000 sessions: {microseconds(find):.0f} µs")
    print(f"length of the JWT: {len(token)} letters, of a session token: 43")
