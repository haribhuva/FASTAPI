"""Everything about members."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path
from pydantic import BaseModel, ConfigDict, StringConstraints
from sqlalchemy.exc import IntegrityError

from app.database import Db
from app.errors import EmailTakenError, MemberNotFoundError, PasswordTooEasyError
from app.login import Email, Librarian, Password
from app.models import LARGEST_ID, Member
from app.passwords import HashingSeat, hash_password, is_too_easy

router = APIRouter(prefix="/members", tags=["members"])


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
def join(new_member: NewMember, db: Db, seat: HashingSeat) -> Member:
    """Join the library. Only a hash of the password is kept."""
    if is_too_easy(new_member.password, new_member.email):
        raise PasswordTooEasyError
    facts = new_member.model_dump(exclude={"password"})
    member = Member(**facts, password_hash=hash_password(new_member.password))
    db.add(member)
    try:
        db.commit()
    except IntegrityError as error:
        raise EmailTakenError from error
    return member


@router.get("/{member_id}", response_model=PublicMember)
def show_member(librarian: Librarian, member: AskedMember) -> Member:
    """Show a member's public facts. Only for librarians."""
    return member
