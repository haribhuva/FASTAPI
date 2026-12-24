"""These tests check the claims of lesson 35."""

import asyncio
from pathlib import Path

import pytest
from sqlalchemy.exc import SQLAlchemyError

from lessons.lesson_35_async.library import Book, listen, open_library
from lessons.lesson_35_async.step2_breaks import (
    add_ten_badly,
    count_books,
    stars_badly,
)
from lessons.lesson_35_async.step3_better import add_book, stars

pytestmark = pytest.mark.anyio


@pytest.mark.filterwarnings("ignore")
async def test_hidden_waiting_is_an_error(tmp_path: Path) -> None:
    engine, new_session = await open_library(tmp_path)
    with pytest.raises(SQLAlchemyError, match="greenlet_spawn has not been called"):
        await stars_badly(new_session, 1)
    await engine.dispose()


async def test_loading_in_advance_works(tmp_path: Path) -> None:
    engine, new_session = await open_library(tmp_path)
    commands = listen(engine)
    assert await stars(new_session, 1) == [5, 3]
    assert len(commands) == 2
    await engine.dispose()


async def test_a_link_can_be_loaded_later_by_name(tmp_path: Path) -> None:
    engine, new_session = await open_library(tmp_path)
    async with new_session() as session:
        book = await session.get_one(Book, 1)
        await session.refresh(book, ["reviews"])
        assert len(book.reviews) == 2
    await engine.dispose()


@pytest.mark.filterwarnings("ignore")
async def test_a_shared_session_loses_the_books(tmp_path: Path) -> None:
    engine, new_session = await open_library(tmp_path)
    answers = await add_ten_badly(new_session)
    assert all(isinstance(answer, SQLAlchemyError) for answer in answers)
    assert await count_books(new_session) == 20
    await engine.dispose()


async def test_each_task_with_its_own_session(tmp_path: Path) -> None:
    engine, new_session = await open_library(tmp_path)
    await asyncio.gather(*[add_book(new_session, f"New {n}") for n in range(10)])
    assert await count_books(new_session) == 30
    await engine.dispose()
