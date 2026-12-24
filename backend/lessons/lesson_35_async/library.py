"""Books with reviews, reached through an asynchronous engine."""

from pathlib import Path

from sqlalchemy import ForeignKey, event
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    reviews: Mapped[list[Review]] = relationship()


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"))
    stars: Mapped[int]


NewSession = async_sessionmaker[AsyncSession]


async def open_library(folder: str | Path) -> tuple[AsyncEngine, NewSession]:
    """Make 20 books, each with two reviews."""
    engine = create_async_engine(f"sqlite+aiosqlite:///{Path(folder) / 'library.db'}")
    async with engine.begin() as connection:
        # create_all is a normal function, so we lend it our connection.
        await connection.run_sync(Base.metadata.create_all)
    new_session = async_sessionmaker(engine, expire_on_commit=False)
    async with new_session() as session:
        for n in range(1, 21):
            reviews = [Review(stars=5), Review(stars=3)]
            session.add(Book(title=f"Book {n}", reviews=reviews))
        await session.commit()
    return engine, new_session


def listen(engine: AsyncEngine) -> list[str]:
    """Return a list to which every later SQL command is added."""
    commands = []

    @event.listens_for(engine.sync_engine, "before_cursor_execute")
    def write_down(connection, cursor, command, *rest) -> None:  # noqa: ANN001, ANN002
        commands.append(" ".join(command.split()))

    return commands
