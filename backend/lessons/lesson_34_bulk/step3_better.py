"""Step 3: the Session keeps its objects right, or it throws them away."""

import tempfile

from sqlalchemy import update
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import listen
from lessons.lesson_34_bulk.library import open_library


def move_copies(session: Session, mode: str | bool = "auto") -> int:
    book = session.get_one(Book, 1)
    all_ten = update(Book).where(Book.copies < 10).values(copies=10)
    session.execute(all_ten, execution_options={"synchronize_session": mode})
    if mode is False:
        session.expire_all()  # we said: no help, so we must do it ourselves
    book.copies += 1
    session.commit()
    return book.copies


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        for mode in ("auto", "evaluate", "fetch", False):
            engine = open_library(folder, 100)
            commands = listen(engine)
            with Session(engine) as session:
                session.execute(update(Book).values(copies=1))
                session.commit()
                commands.clear()
                print(f"{mode!s:<10} after 'one more':", move_copies(session, mode))
            for command in commands[1:-1]:
                print("     ", command[:75])
            engine.dispose()
