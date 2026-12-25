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
    "no_librarian_now",
    "join_blocked",
    "join_known_email",
]

# So many of one kind within five minutes are not normal for a library of our size.
ALARMS: dict[Event, int] = {
    "login_failed": 30,
    "login_blocked": 10,
    "not_allowed": 20,
    "foreign_page": 20,
    "join_blocked": 10,
    "join_known_email": 10,
}
SECONDS = 300

# A patient attacker stays below that. So we also count for each member, for a day.
FAILED_IN_A_DAY = 50
DAY = 86_400
MOST_MEMBERS = 1_000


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
        self.members: dict[int, deque[float]] = {}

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

        if event == "login_failed" and member_id and self.is_long_attack(member_id):
            facts = (FAILED_IN_A_DAY, member_id)
            logger.critical(
                "ALARM: %d times login_failed for member=%s in a day", *facts
            )

    def is_long_attack(self, member_id: int) -> bool:
        now = self.clock()
        with self.lock:
            times = self.members.pop(member_id, None) or deque(maxlen=FAILED_IN_A_DAY)
            times.append(now)
            if len(times) == FAILED_IN_A_DAY and times[0] > now - DAY:
                return True  # and begin to count again
            # Put back at the end, so the first one has been quiet for longest.
            self.members[member_id] = times
            if len(self.members) > MOST_MEMBERS:
                self.members.pop(next(iter(self.members)))
            return False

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
