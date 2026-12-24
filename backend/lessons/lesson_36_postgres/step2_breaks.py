"""Step 2: DO NOT USE IN PRODUCTION. What SQLite accepts, and where it stops."""

import tempfile

from sqlalchemy import Engine, update
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from lessons.lesson_36_postgres.library import Book, attempt, fill, open_sqlite

COMMANDS = {
    "a word as a number": "UPDATE books SET copies = 'many' WHERE id = 1",
    "a title that is too long": "UPDATE books SET title = 'The Life and Opinions "
    "of Tristram Shandy' WHERE id = 1",
    "search for 'dune'": "SELECT title FROM books WHERE title LIKE 'dune'",
}


def try_commands(engine: Engine) -> dict[str, str]:
    return {name: attempt(engine, command) for name, command in COMMANDS.items()}


def two_librarians(engine: Engine) -> str:
    """Asha has not finished with Emma. Meanwhile, Ravi changes Dune."""
    with Session(engine) as asha, Session(engine) as ravi:
        asha.execute(update(Book).where(Book.title == "Emma").values(copies=1))
        try:
            ravi.execute(update(Book).where(Book.title == "Dune").values(copies=0))
            ravi.commit()
        except OperationalError as error:
            return f"Ravi: {error.orig}"
        return "Ravi: saved"


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = open_sqlite(folder)
        fill(engine)
        print(two_librarians(engine))
        for name, result in try_commands(engine).items():
            print(f"{name:26}{result}")
        engine.dispose()
