"""These tests check the claims of lesson 90. More are in app/test_passages.py."""

from collections.abc import Iterator

import pytest
from sqlalchemy.orm import Session

from app.meaning import FakeEmbedder
from app.practice_database import NoPostgresError, practice_database
from lessons.lesson_90_embeddings.library import add_books, practice_texts
from lessons.lesson_90_embeddings.step1_works import by_meaning, by_word
from lessons.lesson_90_embeddings.step2_breaks import NewEmbedder
from lessons.lesson_90_embeddings.step3_better import practice_library, search


@pytest.fixture
def db() -> Iterator[Session]:
    try:
        with practice_texts() as engine, Session(engine) as session:
            yield session
    except NoPostgresError as error:
        pytest.skip(str(error))


@pytest.fixture
def postgres_is_there() -> None:
    try:
        with practice_database():
            pass
    except NoPostgresError as error:
        pytest.skip(str(error))


def test_the_meaning_finds_what_the_letters_do_not(db: Session) -> None:
    assert by_word(db, "boat") == []
    titles = [title for title, _ in by_meaning(db, "boat")]
    assert titles[:2] == ["Moby-Dick", "Treasure Island"]
    assert by_meaning(db, "a captain and a whale")[0][0] == "Moby-Dick"


def test_the_simple_search_always_finds_something(db: Session) -> None:
    assert len(by_meaning(db, "repair the brakes of my car")) == 3


def test_mixed_numbers_find_the_wrong_book(postgres_is_there: None) -> None:
    with practice_texts(books=False) as engine, Session(engine) as mixed:
        add_books(mixed, NewEmbedder(), slice(0, 6))
        add_books(mixed, FakeEmbedder(), slice(6, 12))
        assert by_meaning(mixed, "a captain and a whale")[0][0] != "Moby-Dick"


def test_the_app_says_when_it_finds_nothing(postgres_is_there: None) -> None:
    with practice_library() as library:
        old = FakeEmbedder()
        assert search(library, "a captain and a whale", old)[0][0] == "Moby-Dick"
        assert search(library, "repair the brakes of my car", old) == []
        assert search(library, "a captain and a whale", NewEmbedder()) == []
