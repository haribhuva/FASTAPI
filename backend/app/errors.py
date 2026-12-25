"""The Smart Library's own errors, and the one place that turns them into answers."""

import logging
import math

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DataError, OperationalError, SQLAlchemyError
from sqlalchemy.exc import TimeoutError as PoolTimeoutError

from app.browser_rules import safe_headers
from app.request_facts import request_id
from app.settings import get_settings

logger = logging.getLogger("library")

# PostgreSQL's number for "I waited for a lock, and gave up".
LOCK_NOT_AVAILABLE = "55P03"


class LibraryError(Exception):
    """A problem that a visitor can understand."""

    status_code = 400
    code = "library_error"
    detail = "The library cannot do this"
    headers: dict[str, str] | None = None


class BookNotFoundError(LibraryError):
    status_code = 404
    code = "book_not_found"
    detail = "Book not found"


class MemberNotFoundError(LibraryError):
    status_code = 404
    code = "member_not_found"
    detail = "Member not found"


class EmailTakenError(LibraryError):
    status_code = 409
    code = "email_taken"
    detail = "A member with this email address exists already"


class NotReadyError(LibraryError):
    status_code = 503
    code = "not_ready"
    detail = "The library cannot serve visitors at the moment"


class LibraryBusyError(LibraryError):
    """Too many visitors at once. Better a quick no than a long nothing (lesson 100)."""

    status_code = 503
    code = "library_busy"
    detail = "Please try again in a moment"
    headers = {"Retry-After": "5"}


class LoanNotFoundError(LibraryError):
    status_code = 404
    code = "loan_not_found"
    detail = "Loan not found"


class NotLoggedInError(LibraryError):
    status_code = 401
    code = "not_logged_in"
    detail = "Please log in"


class WrongLoginError(LibraryError):
    status_code = 401
    code = "wrong_login"
    detail = "The email address or the password is wrong"


class TooManyTriesError(LibraryError):
    """The same answer for known and unknown email addresses."""

    status_code = 429
    code = "too_many_tries"
    detail = "Too many wrong logins. Please wait"

    def __init__(self, wait: float) -> None:
        self.headers = {"Retry-After": str(math.ceil(wait))}


class PasswordTooEasyError(LibraryError):
    status_code = 422
    code = "password_too_easy"
    detail = (
        "This password is easy to guess. Take a few words that do not belong together"
    )


class NotAllowedError(LibraryError):
    status_code = 403
    code = "not_allowed"
    detail = "Only librarians may do this"


class NoCopyLeftError(LibraryError):
    status_code = 409
    code = "no_copy_left"
    detail = "All copies of this book are lent"


class TooManyJoinsError(LibraryError):
    status_code = 429
    code = "too_many_joins"
    detail = "Too many new members from your address. Please wait"

    def __init__(self, wait: float) -> None:
        self.headers = {"Retry-After": str(math.ceil(wait))}


class ReviewNotFoundError(LibraryError):
    status_code = 404
    code = "review_not_found"
    detail = "There is no such review"


class TooManyLoansError(LibraryError):
    status_code = 409
    code = "too_many_loans"
    detail = "This member must bring back a book first"


class HasBookAlreadyError(LibraryError):
    status_code = 409
    code = "has_book_already"
    detail = "This member has this book already"


class KeyUsedDifferentlyError(LibraryError):
    status_code = 422
    code = "key_used_differently"
    detail = "This Idempotency-Key belongs to a request with other content"


class BookIsLentError(LibraryError):
    status_code = 409
    code = "book_is_lent"
    detail = "Somebody has this book, so it cannot be deleted"


class AlreadyReviewedError(LibraryError):
    status_code = 409
    code = "already_reviewed"
    detail = "This member has reviewed this book already"


class AiNotReadyError(LibraryError):
    """The text says why. It is for our log, and never for the visitor.

    maybe_paid: we have not waited for the end, but the provider may have worked. Then
    the price stays on the bill (lesson 101).
    """

    def __init__(self, reason: str = "", maybe_paid: bool = False) -> None:
        super().__init__(reason)
        self.maybe_paid = maybe_paid

    status_code = 503
    code = "ai_not_ready"
    detail = "The assistant cannot answer at the moment. The library is open as usual"
    headers = {"Retry-After": "10"}


class AiAnswerUnusableError(LibraryError):
    status_code = 502
    code = "ai_answer_unusable"
    detail = "The assistant gave no usable answer. Please ask in other words"


class BudgetSpentError(LibraryError):
    status_code = 429
    code = "ai_budget_spent"
    detail = "No more questions to the assistant today. Please come back tomorrow"

    def __init__(self, wait: float) -> None:
        self.headers = {"Retry-After": str(math.ceil(wait))}


class NoSummaryError(LibraryError):
    status_code = 404
    code = "no_summary"
    detail = "There is no summary of the reviews yet"


def answer_library_error(request: Request, error: LibraryError) -> JSONResponse:
    """Answer with the status and the code that the error carries."""
    return JSONResponse(
        status_code=error.status_code,
        content={"code": error.code, "detail": error.detail},
        headers=error.headers,
    )


def answer_bad_input(request: Request, error: RequestValidationError) -> JSONResponse:
    """Say what is wrong, but do not repeat what the visitor sent."""
    problems = []
    for problem in error.errors():
        problems.append({"where": problem["loc"], "problem": problem["msg"]})
    return JSONResponse(
        status_code=422,
        content={"code": "bad_input", "detail": "Check your input", "errors": problems},
    )


def answer_busy(request: Request, error: SQLAlchemyError) -> JSONResponse:
    """No free connection, or no lock. The visitor may try again in a moment."""
    name = type(error).__name__
    logger.warning("busy: %s in %s %r", name, request.method, request.url.path)
    return JSONResponse(
        status_code=503,
        content={"code": "library_busy", "detail": "Please try again in a moment"},
        headers={"Retry-After": "5"},
    )


def answer_database_error(request: Request, error: OperationalError) -> JSONResponse:
    """Somebody else held a lock too long: busy. Everything else is a surprise."""
    if getattr(error.orig, "sqlstate", None) == LOCK_NOT_AVAILABLE:
        return answer_busy(request, error)
    raise error


def answer_unusable(request: Request, error: DataError) -> JSONResponse:
    """The database cannot keep this value, such as a text with the character NUL."""
    logger.warning("unusable value in %s %r", request.method, request.url.path)
    return JSONResponse(
        status_code=422,
        content={"code": "unusable_value", "detail": "We cannot save this value"},
    )


def answer_surprise(request: Request, error: Exception) -> JSONResponse:
    """Give the visitor a number, and keep the details in our own log."""
    # This answer is made outside of our middleware, so the header is added here.
    headers = safe_headers(get_settings().environment)
    error_id = request_id.get()
    logger.error("error %s in %s %r", error_id, request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={
            "code": "internal_error",
            "detail": "Something went wrong on our side",
            "error_id": error_id,
        },
        headers={"X-Request-ID": error_id, **headers},
    )


def add_error_handlers(app: FastAPI) -> None:
    """Tell the app which function answers which error."""
    app.add_exception_handler(LibraryError, answer_library_error)
    app.add_exception_handler(RequestValidationError, answer_bad_input)
    app.add_exception_handler(PoolTimeoutError, answer_busy)
    app.add_exception_handler(OperationalError, answer_database_error)
    app.add_exception_handler(DataError, answer_unusable)
    app.add_exception_handler(Exception, answer_surprise)
