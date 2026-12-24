"""Step 1: one model for what comes in, and another for what goes out."""

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Smart Library")


class NewMember(BaseModel):
    """What a visitor sends to join."""

    name: str
    email: str
    password: str


class PublicMember(BaseModel):
    """What everybody may see."""

    id: int
    name: str


@app.post("/members", status_code=201)
def join(new_member: NewMember) -> PublicMember:
    """Join the library. The answer never contains the password."""
    return PublicMember(id=1, name=new_member.name)
