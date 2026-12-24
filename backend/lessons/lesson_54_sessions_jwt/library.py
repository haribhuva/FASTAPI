"""Two members, and two ways to remember who has logged in."""

import secrets
from datetime import UTC, datetime, timedelta

import jwt

# A new key for each run of the lesson. A real app reads it from its settings.
KEY = secrets.token_hex(32)
NAMES = {1: "Asha", 2: "Ben"}


class Sessions:
    """Like a cloakroom: the visitor has a number, and we have the list."""

    def __init__(self) -> None:
        self.members: dict[str, int] = {}

    def start(self, member_id: int) -> str:
        token = secrets.token_urlsafe(32)
        self.members[token] = member_id
        return token

    def who(self, token: str) -> int | None:
        return self.members.get(token)

    def end(self, token: str) -> None:
        self.members.pop(token, None)


def make_jwt(member_id: int, minutes: float = 15, key: str = KEY) -> str:
    """Like a signed paper: everything stands on it, and we keep no list."""
    now = datetime.now(UTC)
    claims = {
        "sub": str(member_id),
        "iss": "smart-library",
        "iat": now,
        "exp": now + timedelta(minutes=minutes),
    }
    return jwt.encode(claims, key, algorithm="HS256")
