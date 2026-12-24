"""Step 2: DO NOT USE IN PRODUCTION. One model is used for everything."""

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Broken Library")


class Member(BaseModel):
    id: int = 0
    name: str
    email: str
    password: str
    is_librarian: bool = False


MEMBERS: list[Member] = []


@app.post("/members", status_code=201)
def join(member: Member) -> Member:
    member.id = len(MEMBERS) + 1
    MEMBERS.append(member)
    return member


@app.get("/members")
def list_members() -> list[Member]:
    return MEMBERS
