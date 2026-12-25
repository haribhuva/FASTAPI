"""Step 3: ask both, and join the two lists by their places."""

import re

from sqlalchemy.orm import Session

from app.meaning import Embedder, get_embedder
from app.passages import nearest, similarity
from lessons.lesson_93_hybrid.library import MEANING, NAMES, practice_library
from lessons.lesson_93_hybrid.step1_works import by_words
from lessons.lesson_93_hybrid.step2_breaks import by_meaning


def join_lists(*lists: list[str], calm: int = 60) -> list[str]:
    """Reciprocal rank fusion: the first place gives 1/61 points, the second 1/62.

    The scores of the two searches cannot be compared. Their places can.
    """
    points: dict[str, float] = {}
    for titles in lists:
        for place, title in enumerate(titles, start=1):
            points[title] = points.get(title, 0) + 1 / (calm + place)
    return sorted(points, key=lambda title: -points[title])


def both(db: Session, embedder: Embedder, words: str) -> list[str]:
    return join_lists(by_words(db, embedder, words), by_meaning(db, embedder, words))


def rerank(db: Session, embedder: Embedder, words: str) -> list[str]:
    """Look at the few best ones again, more exactly: sentence by sentence.

    A real reranker is a model that reads the question and the text together. Ours
    only shows the idea: first quickly and roughly, then slowly and exactly.
    """
    wanted = embedder.question(words)
    names = set(re.findall(r"[^\W_]+", words.lower()))
    texts = {one.title: one.text for one in nearest(db, embedder, wanted, 50)}

    def exactly(title: str) -> float:
        sentences = re.split(r"(?<=[.!?])\s+", texts.get(title, title))
        meanings = embedder.passages(sentences)
        closest = max(similarity(wanted, meaning) for meaning in meanings)
        there = set(re.findall(r"[^\W_]+", " ".join(sentences).lower()))
        return closest + len(names & there) / len(names)

    best = both(db, embedder, words)[:5]
    return sorted(best, key=exactly, reverse=True)


if __name__ == "__main__":
    with practice_library() as db:
        for words in ("Shere Khan", "a boat trip"):
            print(f"{words}: {both(db, get_embedder(), words)[:2]}")
        print(len(MEANING) + len(NAMES), "questions are in measure.py")
