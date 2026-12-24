"""The tables of the library, as Python classes."""

from sqlalchemy import CheckConstraint, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

# The largest number that fits into a normal INTEGER column of PostgreSQL.
LARGEST_ID = 2_147_483_647


class Book(Base):
    __tablename__ = "books"
    __table_args__ = (
        CheckConstraint("pages >= 1", name="pages_are_positive"),
        CheckConstraint("copies >= 0", name="copies_are_not_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    author: Mapped[str] = mapped_column(String(100))
    pages: Mapped[int]
    copies: Mapped[int]


class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(254), unique=True)
