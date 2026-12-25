# Lesson 91: Solutions

## Easy

1. Exact. It needs a few milliseconds.
2. Approximate.
3. Exact, with a normal index on the member. 200 rows are nothing.
4. Exact, or approximate with a high `ef_search`, and a person who looks at it.

## Medium

7 of 8 were found, so 0.875. The number does not say **which** one is missing. If it was the very best one, that is worse than the fourth.

## Hard

`my_wheel.py`:

```python
import numpy as np
from sqlalchemy import Connection, text

from lessons.lesson_91_approximate.library import ask, recall, true_answers


def cheapest(connection: Connection, questions: np.ndarray, wanted: float) -> int:
    true, _ = true_answers(connection, questions)
    for effort in (10, 20, 40, 80, 160, 320):
        connection.execute(text(f"SET LOCAL hnsw.ef_search = {effort}"))
        found, _ = ask(connection, questions)
        if recall(found, true) >= wanted:
            return effort
    raise LookupError("no setting is good enough")
```

`test_my_wheel.py`:

```python
import pytest

from app.practice_database import NoPostgresError
from lessons.lesson_91_approximate.library import (
    build,
    fill,
    make_vectors,
    practice_texts,
    recall,
)
from lessons.lesson_91_approximate.my_wheel import cheapest


def test_recall_by_hand() -> None:
    found, true = [{1, 2, 3, 9}, {5, 6, 7, 8}], [{1, 2, 3, 4}, {5, 6, 7, 8}]
    assert recall(found, true) == 7 / 8


def test_the_cheapest_setting() -> None:
    try:
        with practice_texts(books=False) as engine:
            fill(engine, make_vectors(20_000))
            build(engine)
            with engine.begin() as connection:
                questions = make_vectors(20, seed=7)
                assert cheapest(connection, questions, 0.95) <= 160
                with pytest.raises(LookupError):
                    cheapest(connection, questions, 1.1)
    except NoPostgresError as error:
        pytest.skip(str(error))
```

Use other questions for the choice than for the final test. Otherwise you have only learned these questions by heart.

## Quiz

1. It sorts in one direction. Our texts have 384.
2. Of ten texts that are really nearest, nine were found.
3. The index brought 40 texts, and the condition was applied afterwards.
4. How many candidates the search keeps in mind. More finds more, and takes longer.
5. The exact search is quick enough, and it finds everything.
