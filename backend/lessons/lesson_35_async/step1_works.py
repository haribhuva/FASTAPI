"""Step 1: the Session that you know, with await where it waits."""

import asyncio
import tempfile

from sqlalchemy import select

from lessons.lesson_35_async.library import Book, open_library


async def main(folder: str) -> None:
    engine, new_session = await open_library(folder)
    async with new_session() as session:
        book = await session.get(Book, 1)
        print("found:", book.title)

        book.title = "Emma"  # nothing waits here, so there is no await
        session.add(Book(title="Dune"))
        await session.commit()

        question = select(Book.title).order_by(Book.id).limit(2)
        titles = await session.scalars(question)
        print("titles:", titles.all())
    await engine.dispose()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        asyncio.run(main(folder))
