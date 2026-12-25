"""These tests check the claims of lesson 93."""

from collections.abc import Iterator

import pytest
from sqlalchemy.orm import Session

from app.meaning import FakeEmbedder
from app.practice_database import NoPostgresError
from lessons.lesson_93_hybrid.library import MEANING, NAMES, practice_library
from lessons.lesson_93_hybrid.measure import SEARCHES
from lessons.lesson_93_hybrid.step1_works import by_words
from lessons.lesson_93_hybrid.step2_breaks import by_meaning
from lessons.lesson_93_hybrid.step3_better import both, join_lists


@pytest.fixture(scope="module")
def db() -> Iterator[Session]:
    try:
        with practice_library() as session:
            yield session
    except NoPostgresError as error:
        pytest.skip(str(error))


def test_each_search_is_blind_in_one_eye(db: Session) -> None:
    embedder = FakeEmbedder()
    assert by_words(db, embedder, "a boat trip") == []
    assert by_meaning(db, embedder, "a boat trip")[0] == "Moby-Dick"
    assert by_words(db, embedder, "802701") == ["The Time Machine"]
    assert by_meaning(db, embedder, "802701") == []


def test_words_have_forms(db: Session) -> None:
    assert by_words(db, FakeEmbedder(), "hunted whales") == ["Moby-Dick"]


def test_signs_in_the_question_do_no_harm(db: Session) -> None:
    assert by_words(db, FakeEmbedder(), "Dune' & | !( :*") == []


def test_both_together_find_everything_in_the_first_three(db: Session) -> None:
    for words, right in (MEANING | NAMES).items():
        assert right in both(db, FakeEmbedder(), words)[:3]
    assert set(SEARCHES) == {"words", "meaning", "both", "reranked"}


def test_the_places_count() -> None:
    assert join_lists(["a", "b"], ["b", "c"]) == ["b", "a", "c"]
