"""Step 1: an engine, a connection and a transaction. SQLAlchemy shows its SQL."""

import tempfile
from pathlib import Path

from sqlalchemy import text

from lessons.lesson_27_engine.library import fill, make_engine

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = make_engine(Path(folder) / "library.db")
        fill(engine)
        engine.echo = True  # from here on, show every command

        with engine.connect() as connection:
            question = text("SELECT id, title FROM books WHERE copies > :least")
            for row in connection.execute(question, {"least": 1}):
                print("found:", row.id, row.title)

        with engine.begin() as connection:
            command = text("UPDATE books SET copies = copies + 1 WHERE id = :id")
            connection.execute(command, {"id": 1})

        engine.dispose()
