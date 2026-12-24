"""Everything about members."""

import threading
from typing import Annotated

from fastapi import APIRouter, Depends, Path
from pydantic import BaseModel, ConfigDict, Field

from app.errors import MemberNotFoundError

members_lock = threading.Lock()
router = APIRouter(prefix="/members", tags=["members"])


class NewMember(BaseModel):
    """What a visitor may send to join."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: Annotated[str, Field(min_length=1, max_length=100)]
    email: Annotated[str, Field(min_length=3, max_length=254)]


class StoredMember(NewMember):
    """What the library keeps. Never send this to a visitor."""

    id: int


class PublicMember(BaseModel):
    """What everybody may see about a member."""

    id: int
    name: str


# Members live in memory too, for now.
MEMBERS: dict[int, StoredMember] = {}


def get_member(member_id: Annotated[int, Path(ge=1)]) -> StoredMember:
    """Find the member named in the path, or answer 404."""
    if member_id not in MEMBERS:
        raise MemberNotFoundError
    return MEMBERS[member_id]


AskedMember = Annotated[StoredMember, Depends(get_member)]


@router.post("", status_code=201, response_model=PublicMember)
def join(new_member: NewMember) -> StoredMember:
    """Join the library."""
    # Two requests at once must not get the same number.
    with members_lock:
        member_id = max(MEMBERS, default=0) + 1
        member = StoredMember(id=member_id, **new_member.model_dump())
        MEMBERS[member_id] = member
    return member


@router.get("/{member_id}", response_model=PublicMember)
def show_member(member: AskedMember) -> StoredMember:
    """Show a member's public facts."""
    return member
