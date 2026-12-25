"""Step 3: load once when the app starts, and calculate in a thread."""

import os
from collections.abc import Iterator
from pathlib import Path
from typing import Annotated, Literal

from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field

from lessons.lesson_85_serving_ml.library import ReviewModel, load

FILE = Path(os.environ.get("REVIEW_MODEL", "reviews.npz"))


def open_model() -> Iterator[ReviewModel]:
    """Once for each running app. If the file is missing, the app does not start."""
    model = load(FILE)
    model.predict("warm up")  # the first call is the slowest, so we take it
    yield model


Model = Annotated[ReviewModel, Depends(open_model, scope="lifespan")]


class Review(BaseModel):
    text: Annotated[str, Field(min_length=1, max_length=2_000)]


class Mood(BaseModel):
    good: float
    # Between the two borders, the honest answer is: we do not know.
    mood: Literal["good", "bad", "unsure"]
    # If the answers change one day, we want to know which model gave them.
    model: str = "reviews-1"


app = FastAPI(title="Loads once")


@app.post("/mood")
def mood(review: Review, model: Model) -> Mood:
    good = model.predict(review.text)
    word = "good" if good > 0.7 else "bad" if good < 0.3 else "unsure"
    return Mood(good=round(good, 3), mood=word)


@app.get("/hello")
async def hello() -> dict[str, str]:
    return {"message": "Hello"}
