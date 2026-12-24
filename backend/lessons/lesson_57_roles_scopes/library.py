"""People, their roles, and what each role may do at most."""

import secrets
from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

KEY = secrets.token_hex(32)

SCOPES = {
    "books:write": "Add, change and delete books",
    "loans:read": "Read all loans",
}
MAY = {"member": set(), "librarian": {"books:write", "loans:read"}}

# Weak and quick, only so that this lesson does not wait. See lesson 53.
hasher = PasswordHash((Argon2Hasher(time_cost=1, memory_cost=1024, parallelism=1),))
PASSWORDS = {name: hasher.hash(f"password of {name}") for name in ("asha", "libby")}


def new_roles() -> dict[str, str]:
    return {"asha": "member", "libby": "librarian"}


def make_token(name: str, scopes: list[str]) -> str:
    ends = datetime.now(UTC) + timedelta(minutes=15)
    claims = {"sub": name, "scope": " ".join(scopes), "exp": ends}
    return jwt.encode(claims, KEY, algorithm="HS256")
