"""Step 3: three models, so that nothing private can get in or out by accident."""

from typing import Annotated

from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field, SecretStr

app = FastAPI(title="Smart Library")


class NewMember(BaseModel):
    """What a visitor may send. It has no id and no is_librarian."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: Annotated[str, Field(min_length=1, max_length=100)]
    email: Annotated[str, Field(min_length=3, max_length=254)]
    # SecretStr hides the value when it is printed or written in a log.
    password: Annotated[SecretStr, Field(min_length=12, max_length=128)]


class StoredMember(BaseModel):
    """What the library keeps. This model must never be sent to a visitor."""

    id: int
    name: str
    email: str
    # Lesson 53 replaces this with a safe form of the password.
    password: SecretStr
    is_librarian: bool = False


class PublicMember(BaseModel):
    """What everybody may see."""

    id: int
    name: str


MEMBERS: list[StoredMember] = []


@app.post("/members", status_code=201, response_model=PublicMember)
def join(new_member: NewMember) -> StoredMember:
    """Join the library."""
    member = StoredMember(
        id=len(MEMBERS) + 1,
        name=new_member.name,
        email=new_member.email,
        password=new_member.password,
    )
    MEMBERS.append(member)
    return member


@app.get("/members", response_model=list[PublicMember])
def list_members() -> list[StoredMember]:
    """Show the members, with only their public facts."""
    return MEMBERS
