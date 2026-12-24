"""Tokens for refreshing, and the table that remembers them."""

import hashlib
import secrets
from datetime import UTC, datetime, timedelta

import jwt
from sqlalchemy import DateTime, Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.pool import StaticPool

KEY = secrets.token_hex(32)
ACCESS_TIME = timedelta(minutes=5)
REFRESH_TIME = timedelta(days=30)


class Base(DeclarativeBase):
    pass


class RefreshToken(Base):
    """One line for each refresh token that we ever gave away."""

    __tablename__ = "refresh_tokens"

    fingerprint: Mapped[str] = mapped_column(primary_key=True)
    # All tokens that come from the same login belong to one family.
    family: Mapped[str] = mapped_column(index=True)
    member_id: Mapped[int]
    ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    used: Mapped[bool] = mapped_column(default=False)


def fingerprint(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def make_access_token(member_id: int, now: datetime) -> str:
    claims = {"sub": str(member_id), "exp": now + ACCESS_TIME}
    return jwt.encode(claims, KEY, algorithm="HS256")


def who(access_token: str) -> int | None:
    try:
        claims = jwt.decode(
            access_token, KEY, algorithms=["HS256"], options={"require": ["exp", "sub"]}
        )
    except jwt.InvalidTokenError:
        return None
    return int(claims["sub"])


def in_memory() -> Engine:
    """A database that lives only as long as the program."""
    engine = create_engine("sqlite://", poolclass=StaticPool)
    Base.metadata.create_all(engine)
    return engine


def now() -> datetime:
    return datetime.now(UTC)
