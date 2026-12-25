"""Step 1: PostgreSQL can search for words, not only for letters."""

import re

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.meaning import Embedder
from app.models import Book, Passage
from lessons.lesson_93_hybrid.library import practice_library


def by_words(db: Session, embedder: Embedder, words: str, most: int = 10) -> list[str]:
    """Any of the words may stand there. The more of them, and the rarer, the better."""
    # Only letters and digits, because & | ! have a meaning in to_tsquery.
    wanted = func.to_tsquery("english", " | ".join(re.findall(r"[^\W_]+", words)))
    text = func.to_tsvector("english", Passage.text)
    rank = func.max(func.ts_rank(text, wanted))
    question = (
        select(Book.title)
        .join(Passage, Passage.book_id == Book.id)
        .where(Passage.made_by == embedder.name, text.op("@@")(wanted))
        .group_by(Book.id)
        .order_by(rank.desc(), Book.id)
        .limit(most)
    )
    return list(db.scalars(question))


if __name__ == "__main__":
    from app.meaning import get_embedder

    with practice_library() as db:
        for words in ("hunted whales", "Shere Khan", "a boat trip"):
            print(f"{words}: {by_words(db, get_embedder(), words)}")
