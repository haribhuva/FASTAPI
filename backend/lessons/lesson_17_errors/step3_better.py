"""Step 3: our own errors have one shape, and private details stay private."""

import logging
import uuid
from typing import Annotated

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

logger = logging.getLogger("library")
app = FastAPI(title="Safe errors")

BOOKS = {1: "Dune", 2: "Emma"}


class LibraryError(Exception):
    """A problem that a visitor can understand."""

    status_code = 400
    code = "library_error"
    detail = "The library cannot do this"


class BookNotFoundError(LibraryError):
    status_code = 404
    code = "book_not_found"
    detail = "Book not found"


class BookAlreadyLentError(LibraryError):
    status_code = 409
    code = "book_already_lent"
    detail = "Somebody else has this book"


@app.exception_handler(LibraryError)
def answer_library_error(request: Request, error: LibraryError) -> JSONResponse:
    return JSONResponse(
        status_code=error.status_code,
        content={"code": error.code, "detail": error.detail},
    )


@app.exception_handler(RequestValidationError)
def answer_bad_input(request: Request, error: RequestValidationError) -> JSONResponse:
    """Say what is wrong, but do not repeat what the visitor sent."""
    problems = []
    for problem in error.errors():
        problems.append({"where": problem["loc"], "problem": problem["msg"]})
    return JSONResponse(
        status_code=422,
        content={"code": "bad_input", "detail": "Check your input", "errors": problems},
    )


@app.exception_handler(Exception)
def answer_surprise(request: Request, error: Exception) -> JSONResponse:
    """Give the visitor a number, and keep the details in our own log."""
    error_id = uuid.uuid4().hex[:8]
    logger.error("error %s in %s %s", error_id, request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={
            "code": "internal_error",
            "detail": "Something went wrong on our side",
            "error_id": error_id,
        },
    )


class NewMember(BaseModel):
    name: str
    password: Annotated[str, Field(min_length=12)]


def save_loan(book_id: int) -> None:
    """Pretend that the database refuses us, except for book 2, which is lent."""
    if book_id not in BOOKS:
        raise BookNotFoundError
    if book_id == 2:
        raise BookAlreadyLentError
    raise ConnectionError(
        "cannot reach postgresql://library:not-a-real-password@10.0.0.5/loans"
    )


@app.post("/books/{book_id}/borrow")
def borrow(book_id: int) -> dict[str, str]:
    save_loan(book_id)
    return {"message": "Enjoy your book"}


@app.post("/members", status_code=201)
def join(new_member: NewMember) -> dict[str, str]:
    return {"name": new_member.name}
