# Lesson 99: Solutions

## Easy

1. At the search: the embedder, the passages or the border. Perhaps `read_books` did not run.
2. At the rules and the model.
3. At the border. Or the model wants to please.
4. At the provider. Perhaps the model was changed. This is why you should name an exact version.

## Medium

`my_luck.py`:

```python
from math import sqrt


def luck(good: int, count: int) -> tuple[float, float]:
    share = good / count
    wide = 1.96 * sqrt(share * (1 - share) / count)
    return max(0.0, share - wide), min(1.0, share + wide)
```

14 of 16 are 88%. But anything from about 71% to 100% is still likely. With 875 of 1,000, it is about 85% to 90%. So with 16 questions, "6% better" means nothing. It is one question. (For so few questions, this simple formula is only a rough guess.)

## Hard

`my_guard.py`:

```python
import json
from pathlib import Path


def check(before: dict[str, bool], now: dict[str, bool]) -> list[str]:
    missing = before.keys() - now.keys()
    if missing:
        raise ValueError(f"{len(missing)} old questions are missing")
    return [question for question, good in before.items() if good and not now[question]]


def save(path: Path, results: dict[str, bool]) -> None:
    path.write_text(json.dumps(results, indent=2, ensure_ascii=False))


def load(path: Path) -> dict[str, bool]:
    return json.loads(path.read_text())
```

`test_my_exam.py`:

```python
from pathlib import Path

import pytest

from app.check_answers import run
from app.fake_llm import FakeModel
from app.meaning import FakeEmbedder
from lessons.lesson_99_evaluation.my_guard import check, load, save
from lessons.lesson_99_evaluation.my_luck import luck
from lessons.lesson_99_evaluation.step2_breaks import without_border


def test_luck() -> None:
    low, high = luck(14, 16)
    assert (round(low, 2), high) == (0.71, 1.0)
    low, high = luck(875, 1_000)
    assert (round(low, 2), round(high, 2)) == (0.85, 0.9)


def test_no_step_back(tmp_path: Path) -> None:
    def results(embedder: FakeEmbedder) -> dict[str, bool]:
        return {one.case.question: one.good for one in run(FakeModel(), embedder)}

    save(tmp_path / "last.json", results(FakeEmbedder()))
    before = load(tmp_path / "last.json")
    assert check(before, results(FakeEmbedder())) == []
    assert len(check(before, results(without_border()))) == 4
    with pytest.raises(ValueError):
        check(before, {})
    assert check({"a": True}, {"a": True, "new": False}) == []
```

## Quiz

1. "I don't know" is a right answer, too. Without such questions, a program that always answers looks best.
2. Each one points to another cause: search, model or border.
3. We chose the border with the same questions.
4. It is free, quick and always the same. It finds mistakes in our own code.
5. Repair it, and put the question into the list. So the mistake cannot come back unseen.
