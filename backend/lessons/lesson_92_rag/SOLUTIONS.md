# Lesson 92: Solutions

## Easy

1. Yes.
2. No. Count in the database.
3. No. The model alone can do that.
4. Yes. But it finds the nearest four, and not **all** of them.

## Medium

`my_support.py`:

```python
import re

from app.fake_llm import big_words


def support(answer: str, source: str) -> float:
    words = big_words(re.sub(r"\[\d+\]", "", answer))
    if not words:
        return 0.0
    return len(words & big_words(source)) / len(words)
```

"The tiger Baloo teaches the bear" would get 100%, and it is wrong. The words are there, but not the meaning. And a good answer in other words gets a low number. It is a hint for a person who looks at the worst answers.

## Hard

`my_talk.py`:

```python
def with_memory(questions: list[str]) -> str:
    return " ".join(questions[-2:])
```

`test_my_rag.py`:

```python
from app.meaning import FakeEmbedder
from app.passages import nearest
from lessons.lesson_92_rag.library import practice_library
from lessons.lesson_92_rag.my_support import support
from lessons.lesson_92_rag.my_talk import with_memory

SOURCE = (
    "The Jungle Book by Rudyard Kipling. The boy Mowgli grows up with wolves in "
    "India. The bear Baloo teaches him the law of the jungle."
)


def test_support() -> None:
    good = support("The bear Baloo teaches him the law [1].", SOURCE)
    bad = support("The tiger teaches him to cook soup [1].", SOURCE)
    assert good == 1
    assert bad < 0.6
    assert support("[1]", SOURCE) == 0


def test_the_second_question_needs_the_first() -> None:
    talk = ["Which captain hunts a white whale?", "And where does this happen?"]
    embedder = FakeEmbedder()

    def titles(text: str) -> list[str]:
        with practice_library() as db:
            found = nearest(db, embedder, embedder.question(text), 4)
            return [one.title for one in found]

    assert titles(talk[1]) == []
    assert titles(with_memory(talk))[0] == "Moby-Dick"
```

With twenty questions, the meaning becomes a mix of everything. Many apps first ask a small model: "Write the last question so that it can be understood alone." This costs one more question.

## Quiz

1. "No source, no question."
2. Otherwise it must write something, and so it invents.
3. Whether the source really says this.
4. A small piece has a clear meaning, and we pay for each token.
5. At the search: was the right passage there at all?
