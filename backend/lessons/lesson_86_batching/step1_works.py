"""Step 1: one text after another, or all together. The result is the same."""

import time

import numpy as np

from lessons.lesson_86_batching.library import HeavyModel, make_rows


def compare(count: int, model: HeavyModel) -> tuple[float, float]:
    """Milliseconds for each text: one by one, and together."""
    rows = make_rows(count)
    start = time.perf_counter()
    alone = np.concatenate([model.predict(row[None]) for row in rows])
    between = time.perf_counter()
    together = model.predict(rows)
    end = time.perf_counter()
    assert np.allclose(alone, together, atol=1e-4)
    return (between - start) / count * 1000, (end - between) / count * 1000


if __name__ == "__main__":
    model = HeavyModel()
    compare(8, model)  # warm up
    for count in (1, 8, 32, 128):
        alone, together = compare(count, model)
        print(f"{count:3} texts: alone {alone:.2f} ms each, together {together:.2f} ms")
