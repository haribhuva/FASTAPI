"""Proves the claims made in lesson 8."""

import pytest
from fastapi import FastAPI
from fastapi.exceptions import ResponseValidationError
from fastapi.testclient import TestClient

from lessons.lesson_08_first_api import step1_works, step2_breaks, step3_better

client = TestClient(step1_works.app)
# The broken app should answer like a real server, not stop the test.
broken = TestClient(step2_breaks.app, raise_server_exceptions=False)
better = TestClient(step3_better.app)


def test_the_book_list_is_shown() -> None:
    response = client.get("/books")
    assert response.status_code == 200
    assert response.json()[0] == {"id": "1", "title": "Dune"}


def test_an_unknown_address_gives_404() -> None:
    response = client.get("/nothing")
    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}


def test_a_wrong_method_gives_405() -> None:
    assert client.post("/books").status_code == 405


def test_the_guide_describes_the_function_that_never_runs() -> None:
    description = broken.get("/openapi.json").json()
    assert description["paths"]["/members"]["get"]["summary"] == "List New Members"


def test_the_guide_is_made_from_the_code() -> None:
    assert client.get("/docs").status_code == 200
    description = client.get("/openapi.json").json()
    assert description["paths"]["/books"]["get"]["description"] == "Show every book."


def test_a_forgotten_return_looks_like_success() -> None:
    response = broken.get("/books")
    assert response.status_code == 200
    assert response.json() is None


def test_the_first_function_wins_when_an_address_is_used_twice() -> None:
    assert broken.get("/members").json() == ["Asha", "Ravi"]


def test_a_crash_hides_the_details_and_the_server_carries_on() -> None:
    response = broken.get("/first-author")
    assert response.status_code == 500
    assert response.text == "Internal Server Error"
    assert broken.get("/members").status_code == 200


def test_a_type_hint_makes_the_forgotten_return_loud() -> None:
    app = FastAPI()

    @app.get("/books")
    def list_books() -> list[dict[str, str]]:
        [].copy()

    with pytest.raises(ResponseValidationError):
        TestClient(app).get("/books")


def test_the_repaired_app_answers_every_question() -> None:
    assert better.get("/books").json()[0]["title"] == "Dune"
    assert better.get("/members").json() == ["Asha", "Ravi"]
    assert better.get("/members/new").json() == ["Meera"]
    assert better.get("/first-author").json() == {"author": "Frank Herbert"}
