"""A small model: is a review good or bad? We make it, save it and load it."""

import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np

WORDS = 20_000  # as many places for words as a small real model has
NUMBERS = 256  # for each word

GOOD = "great wonderful loved exciting beautiful brilliant funny charming clever best"
BAD = "boring awful hated slow confusing terrible dull weak silly worst"


def place_of(word: str) -> int:
    """Always the same place for a word. hash() would change with every start."""
    number = 0
    for letter in word:
        number = (number * 31 + ord(letter)) % WORDS
    return number


@dataclass(frozen=True)
class ReviewModel:
    """Two tables of numbers. More than that a model is not."""

    meanings: np.ndarray  # one row of numbers for each word
    weights: np.ndarray  # how much each number speaks for "good"

    def predict(self, text: str) -> float:
        """How likely is it that this review is good? From 0 to 1."""
        places = [place_of(word) for word in re.findall(r"[a-z]+", text.lower())]
        if not places:
            return 0.5
        score = float(self.meanings[places].mean(axis=0) @ self.weights)
        return float(1 / (1 + np.exp(-score)))


def train() -> ReviewModel:
    """Learn from examples: if the guess was wrong, turn the weights a little."""
    dice = np.random.default_rng(85)
    meanings = dice.normal(size=(WORDS, NUMBERS)).astype(np.float32)
    examples = [(place_of(word), 1.0) for word in GOOD.split()]
    examples += [(place_of(word), 0.0) for word in BAD.split()]
    rows = meanings[[place for place, _ in examples]]
    right = np.array([label for _, label in examples])
    weights = np.zeros(NUMBERS, dtype=np.float32)
    for _ in range(200):
        guess = 1 / (1 + np.exp(-(rows @ weights)))
        weights += (0.01 * (right - guess) @ rows).astype(np.float32)
    return ReviewModel(meanings, weights)


def save(model: ReviewModel, file: Path) -> None:
    np.savez(file, meanings=model.meanings, weights=model.weights)


def load(file: Path) -> ReviewModel:
    # allow_pickle=False is the default. It is written here because it matters:
    # with it, the file can hold only numbers, and no program.
    with np.load(file, allow_pickle=False) as tables:
        return ReviewModel(tables["meanings"], tables["weights"])
