"""Proves the claims made in lesson 17."""

import pytest
from fastapi.testclient import TestClient

from lessons.lesson_17_errors import step1_works, step2_breaks, step3_better

works = TestClient(step1_works.app)
broken = TestClient(step2_breaks.app)
better = TestClient(step3_better.app, raise_server_exceptions=False)


def test_our_own_exception_becomes_a_clear_answer() -> None:
    assert works.get("/books/1").json() == {"title": "Dune"}
    response = works.get("/books/9")
    assert response.status_code == 404
    assert response.json() == {"code": "book_not_found", "detail": "Book not found"}


def test_the_broken_version_lies_and_leaks() -> None:
    assert broken.get("/books/9").status_code == 200
    assert broken.post("/books/9/borrow").status_code == 500
    assert "not-a-real-password" in broken.post("/books/1/borrow").text


@pytest.mark.parametrize(
    ("book_id", "status", "code"),
    [
        (9, 404, "book_not_found"),
        (2, 409, "book_already_lent"),
        (1, 500, "internal_error"),
    ],
)
def test_one_handler_answers_the_whole_family(
    book_id: int, status: int, code: str
) -> None:
    response = better.post(f"/books/{book_id}/borrow")
    assert response.status_code == status
    assert response.json()["code"] == code


def test_a_surprise_hides_the_details_but_logs_its_number(
    caplog: pytest.LogCaptureFixture,
) -> None:
    response = better.post("/books/1/borrow")
    assert "password" not in response.text
    assert f"error {response.json()['error_id']} in POST" in caplog.text


def test_the_full_error_still_reaches_the_server() -> None:
    with pytest.raises(ConnectionError):
        TestClient(step3_better.app).post("/books/1/borrow")


def test_bad_input_is_explained_but_not_repeated() -> None:
    response = better.post("/members", json={"password": "short-one"})
    assert response.status_code == 422
    assert [e["where"] for e in response.json()["errors"]] == [
        ["body", "name"],
        ["body", "password"],
    ]
    assert "short-one" not in response.text


def test_an_unknown_page_keeps_the_normal_answer() -> None:
    assert better.get("/nowhere").json() == {"detail": "Not Found"}
