"""Step 1: three loans with their books and members. How many questions?"""

import tempfile

from sqlalchemy import select
from sqlalchemy.orm import Session

from lessons.lesson_33_loading.library import Loan, listen, open_library

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = open_library(folder)
        commands = listen(engine)
        with Session(engine) as session:
            for loan in session.scalars(select(Loan).order_by(Loan.id).limit(3)):
                print(loan.member.name, "has", loan.book.title)
        print("questions:", len(commands))
        for command in commands:
            print("  ", command[command.index("FROM") :])
        engine.dispose()
