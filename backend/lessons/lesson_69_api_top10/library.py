"""Members with a secret column, and a pretended service with facts about books."""

import httpx2
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
from sqlalchemy.pool import StaticPool


class Base(DeclarativeBase):
    pass


class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    password_hash: Mapped[str]
    is_librarian: Mapped[bool] = mapped_column(default=False)


class Book(Base):
    __tablename__ = "books"

    isbn: Mapped[str] = mapped_column(primary_key=True)
    title: Mapped[str]
    pages: Mapped[int]


def filled() -> Engine:
    engine = create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(engine)
    with Session(engine, expire_on_commit=False) as session:
        session.add(Member(name="Asha", password_hash="$argon2id$secret"))
        session.commit()
    return engine


def book_service(request: httpx2.Request) -> httpx2.Response:
    """Somebody else's API. Today, somebody has taken it over."""
    evil = {"title": "Dune" * 100_000, "pages": -5, "is_librarian": True}
    good = {"title": "Dune", "pages": 412, "publisher": "Chilton"}
    return httpx2.Response(200, json=evil if "666" in request.url.path else good)


def ask_service(isbn: str) -> httpx2.Response:
    transport = httpx2.MockTransport(book_service)
    with httpx2.Client(transport=transport, timeout=5) as client:
        return client.get(f"https://books.example/{isbn}")
