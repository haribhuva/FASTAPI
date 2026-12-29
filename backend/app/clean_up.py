"""Throw away what nobody needs any more (lesson 103). The worker does it each hour.

By hand:  uv run python -m app.clean_up
"""

import logging
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete
from sqlalchemy.orm import Session, sessionmaker

from app.database import open_database, rows_changed
from app.models import AiSpending, LendingKey, LoginSession
from app.request_facts import set_up_logs
from app.settings import get_settings

logger = logging.getLogger("library.clean_up")

# Nobody sends the same request again after a week (lesson 40).
KEEP_KEYS = timedelta(days=7)
# Long enough to compare it with the bill of the provider (lesson 96).
KEEP_SPENDING = timedelta(days=90)


def clean_up(new_session: sessionmaker[Session], now: datetime) -> dict[str, int]:
    """Delete old rows, and return how many. It may run twice at the same time."""
    old = {
        "lending keys": delete(LendingKey).where(
            LendingKey.created_at < now - KEEP_KEYS
        ),
        "logins": delete(LoginSession).where(LoginSession.ends_at <= now),
        "spending": delete(AiSpending).where(
            AiSpending.day < (now - KEEP_SPENDING).date()
        ),
    }
    gone = {}
    for name, command in old.items():
        # One transaction for each, so that no lock is held for long (lesson 43).
        with new_session.begin() as db:
            gone[name] = rows_changed(db, command)
    logger.info("clean-up: %s", gone)
    return gone


def main() -> None:
    set_up_logs(get_settings().log_format)
    with contextmanager(open_database)() as new_session:
        clean_up(new_session, datetime.now(UTC))


if __name__ == "__main__":
    main()
