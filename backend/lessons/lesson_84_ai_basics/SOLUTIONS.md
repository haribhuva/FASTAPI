# Lesson 84: Solutions

## Easy

1. A model. Nobody can write rules for all angry sentences.
2. A program. `SELECT count(*)` is right each time.
3. A model, together with your own books. That is lesson 92.
4. A program. "Almost the same" would be wrong here.
5. A model. But somebody should be able to look at the reviews themselves.

## Medium

`my_model.py`:

```python
import random
from collections import Counter, defaultdict

from lessons.lesson_84_ai_basics.library import SENTENCES
from lessons.lesson_84_ai_basics.step1_works import END, NextWord

BEGIN = "^"
Pair = tuple[str, str]


class TwoWords:
    def __init__(self, sentences: list[str]) -> None:
        self.counts: defaultdict[Pair, Counter[str]] = defaultdict(Counter)
        for sentence in sentences:
            words = [BEGIN, *sentence.split(), END]
            for one, two, after in zip(words, words[1:], words[2:], strict=False):
                self.counts[one, two][after] += 1

    def chances(self, one: str, two: str) -> dict[str, float]:
        counts = self.counts[one, two]
        return {word: count / counts.total() for word, count in counts.items()}

    def write(self, start: str, dice: random.Random, most: int = 12) -> str:
        words = [BEGIN, *start.split()]
        while len(words) <= most:
            chances = self.chances(words[-2], words[-1])
            [word] = dice.choices(list(chances), list(chances.values()))
            if word == END:
                break
            words.append(word)
        return " ".join(words[1:])


def share_invented(model: NextWord | TwoWords) -> float:
    dice = random.Random(1)
    written = [model.write("the", dice) for _ in range(1_000)]
    return sum(sentence not in SENTENCES for sentence in written) / 1_000
```

`test_my_model.py`:

```python
from lessons.lesson_84_ai_basics.library import SENTENCES
from lessons.lesson_84_ai_basics.my_model import TwoWords, share_invented
from lessons.lesson_84_ai_basics.step1_works import NextWord


def test_more_context_invents_less() -> None:
    assert share_invented(TwoWords(SENTENCES)) < share_invented(NextWord(SENTENCES))
```

With more context, fewer sentences are invented. The disadvantage: there are many more pairs than words. For most pairs, we have only one example or none. So the model needs much more text, and it repeats what it has read. Real models solve this in another way: similar words have similar numbers, so they learn from each other.

## Hard

`my_search.py`:

```python
from collections import Counter

from lessons.lesson_84_ai_basics.library import SENTENCES
from lessons.lesson_84_ai_basics.step3_better import embed, similarity


def embed_text(text: str) -> dict[str, float]:
    total: Counter[str] = Counter()
    for word in text.split():
        if len(word) > 3:
            total.update(embed(word, SENTENCES))
    return dict(total)


def best(question: str) -> str:
    wanted = embed_text(question)
    scores = {text: similarity(wanted, embed_text(text)) for text in SENTENCES}
    winner = max(SENTENCES, key=lambda text: scores[text])
    if scores[winner] == 0:
        raise LookupError("no sentence fits")
    return winner
```

`test_my_search.py`:

```python
import pytest

from lessons.lesson_84_ai_basics.my_search import best


def test_the_meaning_decides() -> None:
    assert "sail" in best("a sailor on his boat")
    assert "dragon" in best("witch dragon") or "spell" in best("witch dragon")


def test_unknown_words_find_nothing() -> None:
    with pytest.raises(LookupError):
        best("computer program")
```

For unknown words, all similarities are 0. `max` would simply take the first sentence. So a search must also be able to say "nothing fits". We need this again in lesson 92.

## Quiz

1. In training, the numbers are adjusted. In inference, they are only used.
2. It writes what is likely. It cannot see whether it is true.
3. A piece of text that comes often. You pay for each one, in both directions.
4. Both point in the same direction: the model thinks that they mean almost the same.
5. It does not. The program sends the whole talk again with each question.
