# Lesson 54: Solutions

## Easy

1. Session.
2. JWT. Each service can check it alone.
3. Session. It can be ended at once.
4. A signed token is good here. It needs no list, and it runs out by itself.

## Medium

`my_link.py`:

```python
from datetime import UTC, datetime, timedelta

import jwt

from lessons.lesson_54_sessions_jwt.library import KEY


def make_link(report_id: int, minutes: float) -> str:
    claims = {
        "sub": str(report_id),
        "aud": "download",
        "exp": datetime.now(UTC) + timedelta(minutes=minutes),
    }
    return jwt.encode(claims, KEY, algorithm="HS256")


def open_link(token: str) -> int | None:
    try:
        claims = jwt.decode(
            token,
            KEY,
            algorithms=["HS256"],
            audience="download",
            options={"require": ["exp", "aud", "sub"]},
        )
    except jwt.InvalidTokenError:
        return None
    return int(claims["sub"])
```

`test_my_link.py`:

```python
from lessons.lesson_54_sessions_jwt.library import make_jwt
from lessons.lesson_54_sessions_jwt.my_link import make_link, open_link
from lessons.lesson_54_sessions_jwt.step3_better import who_signed


def test_a_link_opens_its_report_for_a_while() -> None:
    assert open_link(make_link(7, minutes=30)) == 7
    assert open_link(make_link(7, minutes=-1)) is None


def test_a_token_is_only_good_for_one_purpose() -> None:
    assert open_link(make_jwt(1)) is None
    assert who_signed(make_link(1, minutes=30)) is None
```

Both use the same key. So the purpose must stand in the token. Otherwise, the link for report 1 would be a login for member 1.

## Hard

`my_sessions.py`:

```python
import secrets
from collections.abc import Callable

IDLE = 30 * 60
LONGEST = 12 * 60 * 60


class CarefulSessions:
    def __init__(self, clock: Callable[[], float]) -> None:
        self.clock = clock
        self.rows: dict[str, tuple[int, float, float]] = {}  # member, start, last

    def start(self, member_id: int) -> str:
        token = secrets.token_urlsafe(32)
        self.rows[token] = (member_id, self.clock(), self.clock())
        return token

    def who(self, token: str) -> int | None:
        if token not in self.rows:
            return None
        member_id, started, last = self.rows[token]
        now = self.clock()
        if now - last > IDLE or now - started > LONGEST:
            del self.rows[token]
            return None
        self.rows[token] = (member_id, started, now)
        return member_id
```

`test_my_sessions.py`:

```python
from lessons.lesson_52_limits.library import Clock
from lessons.lesson_54_sessions_jwt.my_sessions import CarefulSessions


def test_a_quiet_visitor_is_logged_out() -> None:
    clock = Clock()
    sessions = CarefulSessions(clock)
    token = sessions.start(1)
    clock.move(29 * 60)
    assert sessions.who(token) == 1
    clock.move(31 * 60)
    assert sessions.who(token) is None


def test_a_busy_visitor_is_logged_out_after_twelve_hours() -> None:
    clock = Clock()
    sessions = CarefulSessions(clock)
    token = sessions.start(1)
    minutes = 0
    while sessions.who(token):
        clock.move(20 * 60)
        minutes += 20
    assert minutes == 12 * 60 + 20
```

At exactly 12 hours, they are still in. At the next visit, after 12 hours and 20 minutes, they are out.

In the database, each request, even a simple read, would need an `UPDATE` and a commit. Write the time only if the old one is more than, say, five minutes old.

## Quiz

1. HTTP forgets. Each request stands alone.
2. She can read them. If she changes them, the signature does not fit.
3. We decide how it must be signed. Otherwise, the token of an attacker decides.
4. There is no list. The token stays valid until `exp`.
5. A thief who steals the table cannot use the fingerprints as tokens.
