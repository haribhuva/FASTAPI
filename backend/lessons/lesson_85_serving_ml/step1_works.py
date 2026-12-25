"""Step 1: train a model, save it, load it, ask it."""

import tempfile
from pathlib import Path

from lessons.lesson_85_serving_ml.library import load, save, train

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "reviews.npz"
        save(train(), file)
        print(f"the file has {file.stat().st_size / 1_000_000:.0f} MB")
        model = load(file)
    for text in (
        "a wonderful and funny book",
        "boring and much too slow",
        "not boring at all",
        "the book has 300 pages",
    ):
        print(f"{model.predict(text):.2f} {text}")
