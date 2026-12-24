"""Step 2: DO NOT USE IN PRODUCTION. Hidden waiting, and one session for many tasks."""

import asyncio
import tempfile
import warnings

from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from lessons.lesson_35_async.library import Book, NewSession, open_library


async def stars_badly(new_session: NewSession, book_id: int) -> list[int]:
    async with new_session() as session:
        book = await session.get_one(Book, book_id)
        # The mistake: this touches the database, and nothing says await.
        return [review.stars for review in book.reviews]


async def add_book(session: AsyncSession, title: str) -> None:
    session.add(Book(title=title))
    await session.commit()


async def add_ten_badly(new_session: NewSession) -> list[BaseException | None]:
    async with new_session() as session:  # The mistake: one desk for all tasks.
        tasks = [add_book(session, f"New {n}") for n in range(10)]
        return await asyncio.gather(*tasks, return_exceptions=True)


async def count_books(new_session: NewSession) -> int:
    async with new_session() as session:
        return await session.scalar(select(func.count()).select_from(Book))


async def main(folder: str) -> None:
    engine, new_session = await open_library(folder)
    print("1. a hidden question")
    try:
        await stars_badly(new_session, 1)
    except SQLAlchemyError as error:
        print("  ", str(error).split(";")[0])

    print("2. ten tasks add a book, with one session")
    before = await count_books(new_session)
    answers = await add_ten_badly(new_session)
    errors = [answer for answer in answers if answer is not None]
    print("   tasks with an error:", len(errors))
    print("  ", errors[0])
    print("   books saved:", await count_books(new_session) - before)
    await engine.dispose()


if __name__ == "__main__":
    warnings.simplefilter("ignore")  # SQLAlchemy and Python warn here, rightly.
    with tempfile.TemporaryDirectory() as folder:
        asyncio.run(main(folder))
