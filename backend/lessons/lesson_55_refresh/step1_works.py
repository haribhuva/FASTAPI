"""Step 1: a short paper for the work, and a long ticket to get a new paper."""

import secrets

from sqlalchemy import select
from sqlalchemy.orm import Session

from lessons.lesson_55_refresh.library import (
    REFRESH_TIME,
    RefreshToken,
    fingerprint,
    in_memory,
    make_access_token,
    now,
    who,
)


def log_in(session: Session, member_id: int) -> tuple[str, str]:
    """Return an access token and a refresh token."""
    refresh = secrets.token_urlsafe(32)
    session.add(
        RefreshToken(
            fingerprint=fingerprint(refresh),
            family=secrets.token_hex(8),
            member_id=member_id,
            ends_at=now() + REFRESH_TIME,
        )
    )
    session.commit()
    return make_access_token(member_id, now()), refresh


def refresh_simply(session: Session, refresh: str) -> str | None:
    """Give a new access token. The refresh token stays the same."""
    question = (
        select(RefreshToken)
        .where(RefreshToken.fingerprint == fingerprint(refresh))
        .where(RefreshToken.ends_at > now())
    )
    row = session.scalars(question).one_or_none()
    return make_access_token(row.member_id, now()) if row else None


if __name__ == "__main__":
    with Session(in_memory()) as session:
        access, refresh = log_in(session, member_id=1)
        print("access token says:", who(access))
        access = refresh_simply(session, refresh)
        print("after five minutes, a new one says:", who(access))
