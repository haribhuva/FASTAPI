"""Step 3: load in advance, and give each task a session of its own."""

import asyncio
import tempfile

from sqlalchemy.orm import selectinload

from lessons.lesson_35_async.library import Book, NewSession, listen, open_library
from lessons.lesson_35_async.step2_breaks import count_books


async def stars(new_session: NewSession, book_id: int) -> list[int]:
    async with new_session() as session:
        in_advance = [selectinload(Book.reviews)]
        book = await session.get_one(Book, book_id, options=in_advance)
        return [review.stars for review in book.reviews]


async def add_book(new_session: NewSession, title: str) -> None:
    async with new_session() as session:
        session.add(Book(title=title))
        await session.commit()


async def main(folder: str) -> None:
    engine, new_session = await open_library(folder)
    commands = listen(engine)
    print("stars:", await stars(new_session, 1), "questions:", len(commands))
    before = await count_books(new_session)
    await asyncio.gather(*[add_book(new_session, f"New {n}") for n in range(10)])
    print("books saved:", await count_books(new_session) - before)
    await engine.dispose()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        asyncio.run(main(folder))
