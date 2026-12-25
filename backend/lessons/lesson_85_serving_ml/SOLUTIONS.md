# Lesson 85: Solutions

## Easy

1. The lifespan.
2. Each request, before the calculation.
3. Each request.
4. The lifespan. A broken model should not even begin.

## Medium

`my_exam.py`:

```python
from lessons.lesson_85_serving_ml.library import ReviewModel


def check(model: ReviewModel) -> None:
    good = model.predict("a wonderful book")
    bad = model.predict("a boring book")
    if not (good > 0.5 > bad):
        raise RuntimeError(f"this model is broken: {good:.2f} and {bad:.2f}")
```

## Hard

`my_shelf.py`:

```python
from pathlib import Path
from threading import Lock

from lessons.lesson_85_serving_ml.library import ReviewModel, load
from lessons.lesson_85_serving_ml.my_exam import check


class Shelf:
    def __init__(self, file: Path) -> None:
        self.model = load(file)
        check(self.model)
        self.lock = Lock()

    def current(self) -> ReviewModel:
        return self.model

    def replace(self, file: Path) -> None:
        with self.lock:  # two replacements at once would need twice the memory
            new = load(file)
            check(new)
            self.model = new
```

`test_my_shelf.py`:

```python
from pathlib import Path

import pytest

from lessons.lesson_85_serving_ml.library import ReviewModel, save, train
from lessons.lesson_85_serving_ml.my_exam import check
from lessons.lesson_85_serving_ml.my_shelf import Shelf


def test_only_a_good_model_comes_onto_the_shelf(tmp_path: Path) -> None:
    good, bad = tmp_path / "good.npz", tmp_path / "bad.npz"
    model = train()
    check(model)
    save(model, good)
    save(ReviewModel(model.meanings, -model.weights), bad)
    shelf = Shelf(good)
    first = shelf.current()
    with pytest.raises(RuntimeError):
        shelf.replace(bad)
    assert shelf.current() is first
    shelf.replace(good)
    assert shelf.current() is not first
```

`current` needs no lock. `self.model = new` is one single step: a visitor sees the old model or the new one, and never half of each. Take the model **once** at the beginning of a request, and keep it until the end.

With several processes, each has its own shelf. Then a normal release (lesson 80) is simpler.

## Quiz

1. Loading ran on the event loop. Meanwhile it could serve nobody.
2. You see the error at the release, and the old version goes on serving. Otherwise your visitors would find it.
3. The file may contain code, and it runs while loading.
4. It lets go of Python's lock (the GIL, lesson 20) while it calculates with large tables.
5. Four times. Each process has its own memory.
