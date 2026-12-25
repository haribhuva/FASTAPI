"""Which search finds more? The right book in the first place, and in the first 3."""

from app.meaning import get_embedder
from lessons.lesson_93_hybrid.library import (
    MEANING,
    NAMES,
    Search,
    practice_library,
    score,
)
from lessons.lesson_93_hybrid.step1_works import by_words
from lessons.lesson_93_hybrid.step2_breaks import by_meaning
from lessons.lesson_93_hybrid.step3_better import both, rerank

SEARCHES: dict[str, Search] = {
    "words": by_words,
    "meaning": by_meaning,
    "both": both,
    "reranked": rerank,
}

if __name__ == "__main__":
    print("embedder:", get_embedder().name)
    with practice_library() as db:
        for name, search in SEARCHES.items():
            marks = [
                f"{score(db, search, questions, most):4.0%}"
                for questions in (MEANING, NAMES, MEANING | NAMES)
                for most in (1, 3)
            ]
            print(f"{name:9} meaning {marks[:2]} names {marks[2:4]} all {marks[4:]}")
