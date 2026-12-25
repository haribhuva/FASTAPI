# Lesson 93: Solutions

## Easy

1. Words.
2. Meaning.
3. Words. Meaning may help, if other detectives are fine, too.
4. Meaning.

## Medium

- `a`: 1/61 + 1/62 = 0.03252
- `c`: 1/63 + 1/61 = 0.03227
- `b`: 1/62 = 0.01613
- `d`: 1/63 = 0.01587

So the order is `a, c, b, d`. Both books that stand in two lists are in front.

## Hard

`my_weights.py`:

```python
import re


def join_weighted(lists: list[tuple[list[str], float]]) -> list[str]:
    points: dict[str, float] = {}
    for titles, weight in lists:
        if weight == 0:
            continue
        for place, title in enumerate(titles, start=1):
            points[title] = points.get(title, 0) + weight / (60 + place)
    return sorted(points, key=lambda title: -points[title])


def weights(question: str) -> tuple[float, float]:
    """For words, and for meaning."""
    has_name = re.search(r"\d|(?<=\s)[A-Z]", question)
    return (3.0, 1.0) if has_name else (1.0, 1.0)
```

`test_my_weights.py`:

```python
from lessons.lesson_93_hybrid.my_weights import join_weighted, weights
from lessons.lesson_93_hybrid.step3_better import join_lists


def test_by_hand() -> None:
    assert join_lists(["a", "b", "c"], ["c", "a", "d"]) == ["a", "c", "b", "d"]


def test_weights_count() -> None:
    lists = (["a", "b"], ["b", "a"])
    assert join_weighted([(lists[0], 3), (lists[1], 1)]) == ["a", "b"]
    assert join_weighted([(lists[0], 1), (lists[1], 3)]) == ["b", "a"]
    assert join_weighted([(["x"], 0), (["y"], 1)]) == ["y"]


def test_which_weight() -> None:
    assert weights("a book with Van Helsing") == (3.0, 1.0)
    assert weights("the year 802701") == (3.0, 1.0)
    assert weights("a calm story") == (1.0, 1.0)
```

It fails if somebody writes everything in small letters: "van helsing". Or in German, where all nouns have a capital letter. So test it with real questions.

## Quiz

1. A name says nothing about what the text is about.
2. They have different measures. 0.06 may be very good in one, and bad in the other.
3. It looks at a few good ones again, more slowly and more exactly.
4. Common words in the question brought wrong books into the list.
5. Many. With 20 questions, one question alone is 5%. Take at least some hundreds.
