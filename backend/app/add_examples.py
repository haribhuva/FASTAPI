"""Put three books on empty shelves. Run: uv run python -m app.add_examples"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import make_engine
from app.models import Book
from app.settings import get_settings


def add_examples(session: Session) -> int:
    """Add the books only if there are none. Return how many were added."""
    if session.scalars(select(func.count()).select_from(Book)).one() > 0:
        return 0
    books = [
        Book(
            title="Dune",
            author="Frank Herbert",
            pages=412,
            copies=1,
            about="A noble family takes over a desert planet. It is the only place "
            "where a precious spice is found. When enemies attack, the son Paul flees "
            "to the people of the desert.",
        ),
        Book(
            title="Emma",
            author="Jane Austen",
            pages=474,
            copies=2,
            about="Emma is rich, clever and a little spoiled. She tries to find a "
            "husband for her friend Harriet, and makes one mistake after another. In "
            "the end, she understands her own heart.",
        ),
        Book(
            title="Kim",
            author="Rudyard Kipling",
            pages=368,
            copies=1,
            about="An orphan boy grows up on the streets of Lahore. He travels across "
            "India with an old lama, and is trained as a spy.",
        ),
    ]
    session.add_all(books)
    session.commit()
    return len(books)


if __name__ == "__main__":
    engine = make_engine(get_settings().database_address())
    with Session(engine) as session:
        print("books added:", add_examples(session))
    engine.dispose()
