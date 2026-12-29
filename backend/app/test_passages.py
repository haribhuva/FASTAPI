"""Books are found by what they are about (lessons 90 and 92)."""

from collections.abc import Sequence

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app import passages
from app.conftest import do_all_jobs
from app.meaning import FakeEmbedder
from app.models import Book, Passage
from app.passages import cut, make_passages, nearest, read_book
from app.read_books import read_all

Factory = sessionmaker[Session]
WHALE = {
    "title": "Moby-Dick",
    "author": "Herman Melville",
    "pages": 635,
    "about": "A captain hunts a white whale across the ocean.",
}


def titles(client: TestClient, text: str) -> list[str]:
    answer = client.get("/books/by-meaning", params={"text": text})
    assert answer.status_code == 200
    return [book["title"] for book in answer.json()]


def test_a_book_is_found_without_its_own_words(
    client: TestClient, new_session: Factory
) -> None:
    assert client.post("/books", json=WHALE).status_code == 201
    assert titles(client, "a story about ships") == []  # nobody has read it yet
    do_all_jobs(new_session)
    assert titles(client, "a story about ships") == ["Moby-Dick"]
    assert titles(client, "tax law") == []


def test_a_new_text_replaces_the_old_one(
    client: TestClient, new_session: Factory
) -> None:
    client.post("/books", json=WHALE)
    do_all_jobs(new_session)
    changed = client.put("/books/4", json=WHALE | {"about": "Recipes for soup."})
    assert changed.json()["about"] == "Recipes for soup."
    do_all_jobs(new_session)
    assert titles(client, "a story about ships") == []
    assert titles(client, "cooking dinner") == ["Moby-Dick"]
    assert client.delete("/books/4").status_code == 204
    assert titles(client, "cooking dinner") == []


def test_a_list_of_books_does_not_carry_the_long_texts(client: TestClient) -> None:
    assert "about" not in client.get("/books").json()[0]
    assert "desert" in client.get("/books/1").json()["about"]


def test_numbers_of_another_embedder_are_never_compared(new_session: Factory) -> None:
    fake = FakeEmbedder()
    with new_session() as db:
        assert read_all(db) == 3
        meaning = fake.question("a desert planet")
        assert [found.title for found in nearest(db, fake, meaning, 5)] == ["Dune"]
        fake.name = "fake-2"
        assert nearest(db, fake, meaning, 5) == []


def test_reading_a_book_twice_changes_nothing(new_session: Factory) -> None:
    with new_session() as db:
        read_all(db)
        first = [one.text for one in db.scalars(select(Passage))]
        read_all(db)
        assert [one.text for one in db.scalars(select(Passage))] == first
        read_book(db, {"book_id": 99})  # deleted meanwhile


def test_an_old_text_does_not_win_over_a_new_one(
    new_session: Factory, monkeypatch: pytest.MonkeyPatch
) -> None:
    class SlowEmbedder(FakeEmbedder):
        def passages(self, texts: Sequence[str]) -> list[list[float]]:
            with new_session() as other:  # somebody changes the book meanwhile
                other.get_one(Book, 1).about = "Recipes for soup."
                other.commit()
            return super().passages(texts)

    monkeypatch.setattr(passages, "get_embedder", SlowEmbedder)
    with new_session() as db:
        read_book(db, {"book_id": 1})
        db.commit()
        assert db.scalars(select(Passage)).all() == []


def test_passages_end_with_a_sentence_and_overlap() -> None:
    text = " ".join(f"This is the sentence with number {n}." for n in range(40))
    pieces = cut(text, longest=200)
    assert all(len(piece) <= 200 and piece.endswith(".") for piece in pieces)
    for piece, following in zip(pieces, pieces[1:], strict=False):
        assert following.startswith(piece.split(". ")[-1])
    assert cut("word " * 200) == [("word " * 200).strip()]  # one endless sentence
    assert make_passages("Kim", "Rudyard Kipling", " ") == ["Kim by Rudyard Kipling."]


def test_a_text_without_words_is_no_problem() -> None:
    fake = FakeEmbedder()
    assert len(fake.question("?!?")) == 384
