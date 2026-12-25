"""Step 2: only by meaning. Names get lost. DO NOT USE IN PRODUCTION."""

from sqlalchemy.orm import Session

from app.meaning import Embedder, get_embedder
from app.passages import nearest
from lessons.lesson_93_hybrid.library import NAMES, practice_library


def by_meaning(
    db: Session, embedder: Embedder, words: str, most: int = 10
) -> list[str]:
    found = nearest(db, embedder, embedder.question(words), most)
    return list(dict.fromkeys(one.title for one in found))


if __name__ == "__main__":
    with practice_library() as db:
        for words, right in NAMES.items():
            found = by_meaning(db, get_embedder(), words)[:1]
            print(f"{words}: {found} {'' if right in found else '<- wrong'}")
