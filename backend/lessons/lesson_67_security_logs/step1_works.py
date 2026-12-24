"""Step 1: write everything into the log."""

import logging

from lessons.lesson_67_security_logs.library import SECRET, Attempt, show_logs

logger = logging.getLogger("lesson.login")


def log_in(attempt: Attempt) -> bool:
    _, email, password = attempt
    logger.info("login email=%r password=%r", email, password)
    return email == "asha@example.com" and password == SECRET


if __name__ == "__main__":
    show_logs()
    print("welcome" if log_in((5, "asha@example.com", SECRET)) else "wrong")
