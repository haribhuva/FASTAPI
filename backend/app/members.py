"""Everything about members."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.exc import IntegrityError

from app.database import Db
from app.errors import EmailTakenError, MemberNotFoundError
from app.models import LARGEST_ID, Member

router = APIRouter(prefix="/members", tags=["members"])


class NewMember(BaseModel):
    """What a visitor may send to join."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: Annotated[str, Field(min_length=1, max_length=100)]
    email: Annotated[str, Field(min_length=3, max_length=254)]


class PublicMember(BaseModel):
    """What everybody may see about a member."""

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
def join(new_member: NewMember, db: Db) -> Member:
    """Join the library."""
    member = Member(**new_member.model_dump())
    db.add(member)
    try:
        db.commit()
    except IntegrityError as error:
        raise EmailTakenError from error
    return member


@router.get("/{member_id}", response_model=PublicMember)
def show_member(member: AskedMember) -> Member:
    """Show a member's public facts."""
    return member
