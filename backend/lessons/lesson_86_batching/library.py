"""A pretend model whose work is real: large tables of numbers are multiplied."""

import os

# One thread for each calculation. Otherwise all of them fight for the processors, and
# the numbers jump. It must stand before numpy is loaded.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np  # noqa: E402

NUMBERS = 1_024


class HeavyModel:
    """Three layers. It takes one text or many, each as a row of numbers."""

    def __init__(self) -> None:
        dice = np.random.default_rng(86)
        shape = (3, NUMBERS, NUMBERS)
        self.layers = dice.normal(size=shape).astype(np.float32) / NUMBERS**0.5
        self.runs = 0

    def predict(self, rows: np.ndarray) -> np.ndarray:
        self.runs += 1
        for layer in self.layers:
            rows = np.tanh(rows @ layer)
        return rows[:, 0]


def make_rows(count: int) -> np.ndarray:
    dice = np.random.default_rng(count)
    return dice.normal(size=(count, NUMBERS)).astype(np.float32)
