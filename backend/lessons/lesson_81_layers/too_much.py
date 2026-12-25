"""The other extreme: a layer that only hands everything on. Read it, and smile."""

from sqlalchemy.orm import Session

from lessons.lesson_81_layers.library import Book


class BookRepository:
    """A repository: the only place that asks the database for books."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, book_id: int) -> Book | None:
        return self.db.get(Book, book_id)


class BookService:
    def __init__(self, repository: BookRepository) -> None:
        self.repository = repository

    def get(self, book_id: int) -> Book | None:
        return self.repository.get(book_id)


class BookManager:
    def __init__(self, service: BookService) -> None:
        self.service = service

    def get(self, book_id: int) -> Book | None:
        return self.service.get(book_id)
