"""Step 3: write down events without secrets, and ring a bell when there are many."""

import logging
from collections import deque

from lessons.lesson_67_security_logs.library import (
    MEMBERS,
    SECRET,
    Attempt,
    show_logs,
    visits,
)

logger = logging.getLogger("lesson.security")


class Bell:
    """Ring once if an event comes too often within some time."""

    def __init__(self, count: int, seconds: float) -> None:
        self.count = count
        self.seconds = seconds
        self.times: deque[float] = deque()
        self.quiet_until = 0.0

    def rings(self, now: float) -> bool:
        self.times.append(now)
        while self.times[0] <= now - self.seconds:
            self.times.popleft()
        if len(self.times) < self.count or now < self.quiet_until:
            return False
        self.quiet_until = now + self.seconds  # one bell is enough for a while
        return True


class SecurityLog:
    def __init__(self) -> None:
        self.bell = Bell(count=10, seconds=300)

    def login_failed(self, email: str, now: float) -> None:
        # Our own number for the member, or nothing. Never what the visitor typed.
        member = MEMBERS.get(email, "unknown")
        logger.warning("login_failed member=%s", member)
        if self.bell.rings(now):
            logger.critical("ALARM: 10 failed logins within 5 minutes")


def log_in(log: SecurityLog, attempt: Attempt) -> bool:
    now, email, password = attempt
    if email == "asha@example.com" and password == SECRET:
        logger.info("login_ok member=%s", MEMBERS[email])
        return True
    log.login_failed(email, now)
    return False


if __name__ == "__main__":
    show_logs()
    log = SecurityLog()
    for attempt in list(visits())[:12]:
        log_in(log, attempt)
