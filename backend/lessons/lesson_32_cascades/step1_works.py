"""Step 1: go from a book to its loans, and back, without thinking of numbers."""

import tempfile
from pathlib import Path

from sqlalchemy.orm import Session

from lessons.lesson_32_cascades.library import Book, Loan, Review, make_engine

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = make_engine(Path(folder) / "library.db")
        with Session(engine) as session:
            emma = Book(title="Emma")
            emma.reviews.append(Review(stars=5))
            emma.reviews.append(Review(stars=4))
            loan = Loan(member="Asha", book=emma)
            print("before saving:", len(emma.loans), "loan, number", loan.book_id)
            session.add(emma)
            session.commit()

        with Session(engine) as session:
            emma = session.get(Book, 1)
            print("stars:", [review.stars for review in emma.reviews])
            loan = session.get(Loan, 1)
            print(loan.member, "has", loan.book.title, "number", loan.book_id)
        engine.dispose()
