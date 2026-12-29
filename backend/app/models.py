"""The tables of the library, as Python classes."""

from datetime import date, datetime
from typing import Any, TypedDict

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    DDL,
    JSON,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    UniqueConstraint,
    event,
    false,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

# The largest number that fits into a normal INTEGER column of PostgreSQL.
LARGEST_ID = 2_147_483_647

# Without this, SQLite may give the number of a deleted row to a new one.
# Then a repeated "bring back loan 1" could end somebody else's loan.
NEVER_REUSE_NUMBERS = {"sqlite_autoincrement": True}

# So many numbers describe one text (lesson 90). SQLite has no vectors, only JSON.
NUMBERS = 384
Meaning = Vector(NUMBERS).with_variant(JSON(), "sqlite")
# The migrations do the same. These lines are for tests, which make tables without them.
for part in ("vector", "pg_trgm"):
    event.listen(
        Base.metadata,
        "before_create",
        DDL(f"CREATE EXTENSION IF NOT EXISTS {part}").execute_if(dialect="postgresql"),
    )

# lazy="raise": whoever needs a linked thing must load it with the question.
# So a page can never send hundreds of hidden questions (lesson 33).


class Book(Base):
    __tablename__ = "books"
    __table_args__ = (
        CheckConstraint("pages >= 1", name="pages_are_positive"),
        CheckConstraint("copies >= 0", name="copies_are_not_negative"),
        # It knows which titles contain which three letters. So a search for a rare word
        # does not read all books (lesson 100). SQLite makes an ordinary index.
        Index(
            "ix_books_title_parts",
            "title",
            postgresql_using="gin",
            postgresql_ops={"title": "gin_trgm_ops"},
        ),
        NEVER_REUSE_NUMBERS,
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    author: Mapped[str] = mapped_column(String(100))
    pages: Mapped[int]
    # Copies that stand on the shelf now. Lent copies are not counted.
    copies: Mapped[int]
    # What the book is about. It may be long, so lists of books do not load it:
    # whoever needs it must ask for it (undefer).
    about: Mapped[str] = mapped_column(
        Text, server_default="", deferred=True, deferred_raiseload=True
    )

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
    answer: Mapped[dict[str, object] | None] = mapped_column(JSON(none_as_null=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class JobFacts(TypedDict, total=False):
    """What a job needs to know. Each kind of job uses only some of these."""

    book_id: int
    member_id: int
    due_on: str


class Job(Base):
    """Work that a worker does later. When it is done, the row is deleted."""

    __tablename__ = "jobs"
    __table_args__ = NEVER_REUSE_NUMBERS

    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str] = mapped_column(String(50))
    # Only numbers of rows, and no email address. The worker looks it up.
    facts: Mapped[JobFacts] = mapped_column(JSON)
    tries: Mapped[int]
    # Not before this time. Also: until then, a worker has borrowed the job.
    run_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)


class Passage(Base):
    """A piece of what we know about a book, with numbers for its meaning."""

    __tablename__ = "passages"
    __table_args__ = (
        UniqueConstraint("book_id", "made_by", "place"),
        NEVER_REUSE_NUMBERS,
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"))
    # Numbers of two different embedders must never be compared (lesson 90).
    made_by: Mapped[str] = mapped_column(String(100))
    place: Mapped[int]
    text: Mapped[str] = mapped_column(Text)
    # Any, because pgvector does not say which type it gives back.
    meaning: Mapped[Any] = mapped_column(Meaning)

    book: Mapped[Book] = relationship(lazy="raise")


class ReviewSummary(Base):
    """What readers think, in a few words. An AI wrote it from the reviews."""

    __tablename__ = "review_summaries"

    book_id: Mapped[int] = mapped_column(
        ForeignKey("books.id", ondelete="CASCADE"), primary_key=True
    )
    # How many reviews there were at that time.
    reviews: Mapped[int]
    facts: Mapped[dict[str, object]] = mapped_column(JSON)


class AiSpending(Base):
    """What the AI has cost on one day. The member 0 stands for all together."""

    __tablename__ = "ai_spending"

    day: Mapped[date] = mapped_column(primary_key=True)
    # No foreign key, because there is no member 0.
    member_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    # In millionths of a dollar. Whole numbers, because money must not be rounded.
    millionths: Mapped[int]
