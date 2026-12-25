"""Everything about members."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path, Request
from pydantic import BaseModel, ConfigDict, StringConstraints
from sqlalchemy.exc import IntegrityError

from app.cache import common_memory
from app.database import Db
from app.errors import (
    EmailTakenError,
    MemberNotFoundError,
    PasswordTooEasyError,
    TooManyJoinsError,
)
from app.limits import Buckets, one_visitor
from app.login import Email, Librarian, Password
from app.models import LARGEST_ID, Member
from app.passwords import HashingSeat, hash_password, is_too_easy
from app.security_log import security_log

router = APIRouter(prefix="/members", tags=["members"])
# New members from one address: 10, and then one in 10 minutes. Without this, one person
# with a hundred invented accounts takes all books home (lesson 101).
joins = Buckets(10, 1 / 600, shared=common_memory(), name="join")


class NewMember(BaseModel):
    """What a visitor may send to join."""

    model_config = ConfigDict(extra="forbid")

    # Only these are tidied. Spaces around a password belong to the password.
    name: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
    ]
    email: Email
    password: Password


class PublicMember(BaseModel):
    """The few facts about a member that the API shows."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


def get_member(member_id: Annotated[int, Path(ge=1, le=LARGEST_ID)], db: Db) -> Member:
    """Find the member named in the path, or answer 404."""
    member = db.get(Member, member_id)
    if member is None:
        raise MemberNotFoundError
    return member


AskedMember = Annotated[Member, Depends(get_member)]


@router.post("", status_code=201, response_model=PublicMember)
def join(
    # First the seat, then the database. Otherwise all who wait for a seat hold a
    # place at the door of the database, and the library is closed (lesson 101).
    seat: HashingSeat,
    new_member: NewMember,
    request: Request,
    db: Db,
) -> Member:
    """Join the library. Only a hash of the password is kept."""
    address = one_visitor(request.client.host) if request.client else "unknown"
    wait = joins.wait_for(address)
    if wait > 0:
        security_log.note("join_blocked")
        raise TooManyJoinsError(wait)
    if is_too_easy(new_member.password, new_member.email):
        raise PasswordTooEasyError
    facts = new_member.model_dump(exclude={"password"})
    member = Member(**facts, password_hash=hash_password(new_member.password))
    db.add(member)
    try:
        db.commit()
    except IntegrityError as error:
        security_log.note("join_known_email")
        raise EmailTakenError from error
    return member


@router.get("/{member_id}", response_model=PublicMember)
def show_member(librarian: Librarian, member: AskedMember) -> Member:
    """Show a member's public facts. Only for librarians."""
    return member
