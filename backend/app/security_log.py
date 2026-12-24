"""Write down what concerns security, and ring a bell if it is too much (lesson 67)."""

import logging
import time
from collections import deque
from collections.abc import Callable
from threading import Lock
from typing import Literal

logger = logging.getLogger("library.security")

Event = Literal[
    "login_ok",
    "login_failed",
    "login_blocked",
    "password_changed",
    "not_allowed",
    "foreign_page",
    "became_librarian",
]

# So many of one kind within five minutes are not normal for a library of our size.
ALARMS: dict[Event, int] = {
    "login_failed": 30,
    "login_blocked": 10,
    "not_allowed": 20,
    "foreign_page": 20,
}
SECONDS = 300


class SecurityLog:
    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self.clock = clock
        self.lock = Lock()
        self.forget()

    def forget(self) -> None:
        """Begin again with empty lists. The tests need this."""
        self.times: dict[Event, deque[float]] = {
            event: deque(maxlen=count) for event, count in ALARMS.items()
        }
        self.quiet_until: dict[Event, float] = {}

    def note(self, event: Event, member_id: int | None = None) -> None:
        """One line for one event. It has our number of the member, and no more.

        Never give it what a visitor typed. People type passwords into wrong fields.
        """
        calm = event in {"login_ok", "password_changed"}
        level = logging.INFO if calm else logging.WARNING
        logger.log(level, "%s member=%s", event, member_id or "unknown")
        if event in ALARMS and self.is_too_much(event):
            minutes = SECONDS // 60
            facts = (ALARMS[event], event, minutes)
            logger.critical("ALARM: %d times %s within %d minutes", *facts)

    def is_too_much(self, event: Event) -> bool:
        now = self.clock()
        with self.lock:
            times = self.times[event]
            times.append(now)  # a full deque forgets its oldest entry by itself
            enough = len(times) == ALARMS[event] and times[0] > now - SECONDS
            if not enough or now < self.quiet_until.get(event, now):
                return False
            self.quiet_until[event] = now + SECONDS  # one bell is enough for a while
            return True


security_log = SecurityLog()
