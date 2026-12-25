"""Who are you, and what may you do? Login, logout and the rules for routes."""

import hashlib
import secrets
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, Request, Response
from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from sqlalchemy import delete, select

from app.cache import common_memory
from app.database import Db
from app.errors import (
    NotAllowedError,
    NotLoggedInError,
    PasswordTooEasyError,
    TooManyTriesError,
    WrongLoginError,
)
from app.limits import LoginGuard, one_visitor
from app.models import LoginSession, Member
from app.passwords import HashingSeat, check_password, hash_password, is_too_easy
from app.security_log import security_log
from app.settings import get_settings

COOKIE = "library_session"
SESSION_TIME = timedelta(hours=12)

settings = get_settings()
router = APIRouter(tags=["login"])
guard = LoginGuard(shared=common_memory())

# The password, the kept hash and the email address go in.
CheckPassword = Callable[[str, str | None, str], tuple[bool, str | None]]

# Asha@Example.com and asha@example.com are the same person.
Email = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, to_lower=True, min_length=3, max_length=254
    ),
]
Password = Annotated[str, Field(min_length=15, max_length=128)]


class Login(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: Email
    # No minimum here: a short password is simply wrong.
    password: Annotated[str, Field(max_length=128)]


class PasswordChange(BaseModel):
    model_config = ConfigDict(extra="forbid")

    old_password: Annotated[str, Field(max_length=128)]
    new_password: Password


class Me(BaseModel):
    """What members may see about themselves."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    is_librarian: bool


def fingerprint(token: str) -> str:
    """Only this is saved. Whoever steals the table cannot use it to log in.

    A quick hash is right here: nobody can guess 256 random bits.
    """
    return hashlib.sha256(token.encode()).hexdigest()


def get_now() -> datetime:
    """A dependency, so that a test can move the clock."""
    return datetime.now(UTC)


Now = Annotated[datetime, Depends(get_now)]
Token = Annotated[str | None, Cookie(alias=COOKIE, max_length=100)]


def get_current_member(db: Db, now: Now, token: Token = None) -> Member:
    """Who is asking? Without a valid session, the answer is 401."""
    if token is None:
        raise NotLoggedInError
    question = (
        select(Member)
        .join(LoginSession, LoginSession.member_id == Member.id)
        .where(LoginSession.fingerprint == fingerprint(token))
        .where(LoginSession.ends_at > now)
    )
    member = db.scalars(question).one_or_none()
    if member is None:
        raise NotLoggedInError
    return member


CurrentMember = Annotated[Member, Depends(get_current_member)]


def get_librarian(member: CurrentMember) -> Member:
    """Only librarians get past this point. All others get 403."""
    if not member.is_librarian:
        security_log.note("not_allowed", member.id)
        raise NotAllowedError
    return member


Librarian = Annotated[Member, Depends(get_librarian)]


def get_password_check(request: Request, seat: HashingSeat) -> CheckPassword:
    """Check a password, but only if this visitor has not guessed too often."""
    address = one_visitor(request.client.host) if request.client else "unknown"

    def check(password: str, stored: str | None, email: str) -> tuple[bool, str | None]:
        wait = guard.wait_for(address, email)
        if wait > 0:
            security_log.note("login_blocked")
            raise TooManyTriesError(wait)
        right, new_hash = check_password(password, stored)
        if right:
            guard.was_right(address, email)
        return right, new_hash

    return check


PasswordCheck = Annotated[CheckPassword, Depends(get_password_check)]


def start_session(db: Db, response: Response, member: Member, now: datetime) -> None:
    """Save a new session, and give its token to the browser."""
    token = secrets.token_urlsafe(32)
    ends_at = now + SESSION_TIME
    db.execute(delete(LoginSession).where(LoginSession.ends_at <= now))
    db.add(
        LoginSession(
            fingerprint=fingerprint(token), member_id=member.id, ends_at=ends_at
        )
    )
    db.commit()
    response.set_cookie(
        COOKIE,
        token,
        max_age=int(SESSION_TIME.total_seconds()),
        httponly=True,  # scripts cannot read it
        secure=settings.secure_cookies,  # it travels only over HTTPS
        samesite="lax",  # other websites cannot send it along with a form
    )


def get_unchanged(db: Db, member_id: int, stored: str | None) -> Member:
    """Lock the member, and make sure that the password is still the checked one.

    The check takes long. Meanwhile another request may have changed the password.
    """
    question = select(Member).where(Member.id == member_id).with_for_update()
    member = db.scalars(question).one_or_none()
    if member is None or member.password_hash != stored:
        raise WrongLoginError
    return member


@router.post("/login", response_model=Me)
def log_in(
    # First the seat, then the database (lesson 101).
    check: PasswordCheck,
    login: Login,
    response: Response,
    db: Db,
    now: Now,
) -> Member:
    """Start a session. The answer never says what exactly was wrong."""
    known = select(Member.id, Member.password_hash).where(Member.email == login.email)
    member_id, stored = db.execute(known).one_or_none() or (None, None)
    db.rollback()  # Give the connection back. Others need it during the slow check.
    right, new_hash = check(login.password, stored, login.email)
    if member_id is None or not right:
        security_log.note("login_failed", member_id)
        raise WrongLoginError
    member = get_unchanged(db, member_id, stored)
    if new_hash is not None:
        member.password_hash = new_hash
    start_session(db, response, member, now)
    security_log.note("login_ok", member_id)
    return member


@router.post("/logout", status_code=204)
def log_out(response: Response, db: Db, token: Token = None) -> None:
    """End this session, here and in the database."""
    if token is not None:
        ended = LoginSession.fingerprint == fingerprint(token)
        db.execute(delete(LoginSession).where(ended))
        db.commit()
    response.delete_cookie(COOKIE)


@router.get("/me", response_model=Me)
def show_me(me: CurrentMember) -> Member:
    """Show who is logged in."""
    return me


@router.delete("/me/sessions", status_code=204)
def log_out_everywhere(response: Response, me: CurrentMember, db: Db) -> None:
    """End all sessions of this member, on every device."""
    db.execute(delete(LoginSession).where(LoginSession.member_id == me.id))
    db.commit()
    response.delete_cookie(COOKIE)


@router.put("/me/password", status_code=204)
def change_password(
    # First: do not hold a connection while waiting for a seat.
    check: PasswordCheck,
    change: PasswordChange,
    response: Response,
    me: CurrentMember,
    db: Db,
    now: Now,
) -> None:
    """Set a new password, end all sessions, and start a new one for this device."""
    my_id, me_email, stored = me.id, me.email, me.password_hash
    db.rollback()  # Give the connection back during the slow work.
    right, _ = check(change.old_password, stored, me_email)
    if not right:
        security_log.note("login_failed", my_id)
        raise WrongLoginError
    if is_too_easy(change.new_password, me_email):
        raise PasswordTooEasyError
    new_hash = hash_password(change.new_password)
    me = get_unchanged(db, my_id, stored)
    me.password_hash = new_hash
    db.execute(delete(LoginSession).where(LoginSession.member_id == me.id))
    start_session(db, response, me, now)
    security_log.note("password_changed", my_id)
