"""The tables of the library, as Python classes."""

from datetime import date, datetime
from typing import Any

from sqlalchemy import JSON, CheckConstraint, DateTime, ForeignKey, String, false, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

# The largest number that fits into a normal INTEGER column of PostgreSQL.
LARGEST_ID = 2_147_483_647

# Without this, SQLite may give the number of a deleted row to a new one.
# Then a repeated "bring back loan 1" could end somebody else's loan.
NEVER_REUSE_NUMBERS = {"sqlite_autoincrement": True}

# lazy="raise": whoever needs a linked thing must load it with the question.
# So a page can never send hundreds of hidden questions (lesson 33).


class Book(Base):
    __tablename__ = "books"
    __table_args__ = (
        CheckConstraint("pages >= 1", name="pages_are_positive"),
        CheckConstraint("copies >= 0", name="copies_are_not_negative"),
        NEVER_REUSE_NUMBERS,
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    author: Mapped[str] = mapped_column(String(100))
    pages: Mapped[int]
    # Copies that stand on the shelf now. Lent copies are not counted.
    copies: Mapped[int]

    # Reviews are useless without their book, so they go with it.
    reviews: Mapped[list[Review]] = relationship(
        back_populates="book",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
    )
    # Somebody has the book at home, so the database refuses to delete it.
    loans: Mapped[list[Loan]] = relationship(
        back_populates="book", passive_deletes="all", lazy="raise"
    )


class Member(Base):
    __tablename__ = "members"
    __table_args__ = NEVER_REUSE_NUMBERS

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(254), unique=True)
    # Members from the time before lesson 53 have none, and cannot log in.
    password_hash: Mapped[str | None] = mapped_column(String(255))
    is_librarian: Mapped[bool] = mapped_column(default=False, server_default=false())


class LoginSession(Base):
    """One login on one device. Only a fingerprint of the token is kept."""

    __tablename__ = "login_sessions"

    fingerprint: Mapped[str] = mapped_column(String(64), primary_key=True)
    member_id: Mapped[int] = mapped_column(
        ForeignKey("members.id", ondelete="CASCADE"), index=True
    )
    ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)


class Loan(Base):
    """A book that a member has now. When it comes back, the row is deleted."""

    __tablename__ = "loans"
    __table_args__ = NEVER_REUSE_NUMBERS

    id: Mapped[int] = mapped_column(primary_key=True)
    # PostgreSQL makes no index for a foreign key by itself (lesson 41).
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), index=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id"), index=True)
    due_on: Mapped[date]

    book: Mapped[Book] = relationship(back_populates="loans", lazy="raise")
    member: Mapped[Member] = relationship(lazy="raise")


class Review(Base):
    """What a member thinks of a book. The pair is the key: one review for each."""

    __tablename__ = "reviews"
    __table_args__ = (
        CheckConstraint("stars BETWEEN 1 AND 5", name="stars_from_1_to_5"),
    )

    book_id: Mapped[int] = mapped_column(
        ForeignKey("books.id", ondelete="CASCADE"), primary_key=True
    )
    # The primary key helps only questions that begin with the book.
    member_id: Mapped[int] = mapped_column(
        ForeignKey("members.id"), primary_key=True, index=True
    )
    stars: Mapped[int]
    comment: Mapped[str] = mapped_column(String(2_000))

    book: Mapped[Book] = relationship(back_populates="reviews", lazy="raise")


class LendingKey(Base):
    """The answer to a request with an Idempotency-Key, so that it can be repeated.

    The loan may be gone when the visitor asks again. So the answer is kept here.
    """

    __tablename__ = "lending_keys"

    key: Mapped[str] = mapped_column(String(100), primary_key=True)
    book_id: Mapped[int]
    member_id: Mapped[int]
    answer: Mapped[dict[str, Any] | None] = mapped_column(JSON(none_as_null=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class Job(Base):
    """Work that a worker does later. When it is done, the row is deleted."""

    __tablename__ = "jobs"
    __table_args__ = NEVER_REUSE_NUMBERS

    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str] = mapped_column(String(50))
    # Only numbers of rows, and no email address. The worker looks it up.
    facts: Mapped[dict[str, Any]] = mapped_column(JSON)
    tries: Mapped[int]
    # Not before this time. Also: until then, a worker has borrowed the job.
    run_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
