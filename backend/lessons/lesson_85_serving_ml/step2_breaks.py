"""Step 2: load the model for each visitor, on the event loop.

DO NOT USE IN PRODUCTION.
"""

import os
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel

from lessons.lesson_85_serving_ml.library import load

app = FastAPI(title="Loads again and again")
FILE = Path(os.environ.get("REVIEW_MODEL", "reviews.npz"))


class Review(BaseModel):
    text: str


@app.post("/mood")
async def mood(review: Review) -> dict[str, float]:
    # Two mistakes: the file is read each time, and meanwhile the event loop stands.
    return {"good": load(FILE).predict(review.text)}


@app.get("/hello")
async def hello() -> dict[str, str]:
    return {"message": "Hello"}
