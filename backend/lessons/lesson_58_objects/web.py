"""The parts that all steps share: a session, and who is asking."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request
from sqlalchemy.orm import Session

from lessons.lesson_58_objects.library import Member


def get_db(request: Request) -> Iterator[Session]:
    with Session(request.app.state.engine) as session:
        yield session


Db = Annotated[Session, Depends(get_db)]


def get_current_member(
    db: Db, x_member: Annotated[int | None, Header()] = None
) -> Member:
    """Only for this lesson: a real app looks at the session cookie (lesson 54)."""
    member = db.get(Member, x_member) if x_member else None
    if member is None:
        raise HTTPException(401, "Please log in")
    return member


Me = Annotated[Member, Depends(get_current_member)]
