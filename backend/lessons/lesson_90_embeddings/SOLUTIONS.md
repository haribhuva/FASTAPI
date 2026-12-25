# Lesson 90: Solutions

## Easy

1. Letters. A number has no meaning.
2. Meaning.
3. Letters. By meaning, you might also get other authors of that time.
4. Meaning. The text perhaps says "lonely" or "nobody else".

## Medium

`my_similar.py`:

```python
from sqlalchemy import select
from sqlalchemy.orm import Session

from lessons.lesson_90_embeddings.library import Text


def like_this(db: Session, title: str, most: int = 2) -> list[str]:
    book = db.scalars(select(Text).where(Text.title == title)).one()
    question = (
        select(Text.title)
        .where(Text.id != book.id)
        .order_by(Text.meaning.cosine_distance(book.meaning), Text.id)
        .limit(most)
    )
    return list(db.scalars(question))
```

The book has its numbers already. So this is very cheap.

## Hard

`my_border.py`:

```python
def best_border(inside: list[float], outside: list[float]) -> tuple[float, int]:
    def mistakes(border: float) -> int:
        missing = sum(value < border for value in inside)
        foreign = sum(value >= border for value in outside)
        return missing + foreign

    values = sorted([*inside, *outside])
    middles = [(a + b) / 2 for a, b in zip(values, values[1:], strict=False)]
    best = min([0.0, *middles, 1.0], key=mistakes)
    return best, mistakes(best)
```

`test_my_search.py`:

```python
import pytest
from sqlalchemy.orm import Session

from app.practice_database import NoPostgresError
from lessons.lesson_90_embeddings.library import practice_texts
from lessons.lesson_90_embeddings.my_border import best_border
from lessons.lesson_90_embeddings.my_similar import like_this


def test_a_similar_book() -> None:
    try:
        with practice_texts() as engine, Session(engine) as db:
            similar = like_this(db, "Moby-Dick")
    except NoPostgresError as error:
        pytest.skip(str(error))
    assert similar[0] == "Treasure Island"
    assert "Moby-Dick" not in similar


def test_the_border() -> None:
    border, mistakes = best_border([0.58, 0.64, 0.7, 0.45], [0.41, 0.48, 0.44])
    assert mistakes == 1
    assert 0.44 < border < 0.58
    assert best_border([0.9], [0.1]) == (0.5, 0)
```

One mistake remains, wherever you put the border. For a search page, a foreign book is not bad: the visitor sees it and goes on. For an assistant that answers from this book, it is bad. There, take the higher border.

## Quiz

1. The same direction, so the same meaning, as far as the embedder can see.
2. The nearest ones always exist, even if they are far away.
3. You get nonsense, and no error message.
4. It may take long, and the visitor should not wait. And a job does not get lost.
5. About ten times. It reads every row.
