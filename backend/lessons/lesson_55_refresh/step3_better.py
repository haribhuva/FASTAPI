"""Step 3: each ticket works once. If one comes twice, the whole family ends."""

import secrets
from datetime import datetime

from sqlalchemy import delete, select, update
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
from lessons.lesson_55_refresh.step1_works import log_in


class PleaseLogInError(Exception):
    """The ticket is unknown, too old, or was used before."""


def refresh(session: Session, old: str, at: datetime | None = None) -> tuple[str, str]:
    """Take the old ticket away. Return a new paper and a new ticket."""
    at = at or now()
    # Look and mark in one step, so that two requests cannot both win (lesson 39).
    take = (
        update(RefreshToken)
        .where(RefreshToken.fingerprint == fingerprint(old))
        .where(RefreshToken.used.is_(False), RefreshToken.ends_at > at)
        .values(used=True)
        .returning(RefreshToken.member_id, RefreshToken.family)
    )
    row = session.execute(take).one_or_none()
    if row is None:
        end_family_of(session, old)
        raise PleaseLogInError
    ticket = secrets.token_urlsafe(32)
    session.add(
        RefreshToken(
            fingerprint=fingerprint(ticket),
            family=row.family,
            member_id=row.member_id,
            ends_at=at + REFRESH_TIME,
        )
    )
    session.commit()
    return make_access_token(row.member_id, at), ticket


def end_family_of(session: Session, ticket: str) -> None:
    """Log out this login on every copy, the honest one and the stolen one."""
    family = select(RefreshToken.family).where(
        RefreshToken.fingerprint == fingerprint(ticket)
    )
    session.execute(
        delete(RefreshToken).where(RefreshToken.family.in_(family)),
        execution_options={"synchronize_session": False},
    )
    session.commit()


if __name__ == "__main__":
    with Session(in_memory()) as session:
        _, first = log_in(session, member_id=1)
        stolen = first
        access, second = refresh(session, first)
        print("Asha gets a paper for", who(access), "and a new ticket")
        for name, ticket in (("the thief", stolen), ("Asha", second)):
            try:
                refresh(session, ticket)
            except PleaseLogInError:
                print(name, "must log in with the password")
