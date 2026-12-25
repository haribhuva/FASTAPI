"""Step 3: a time limit, a fuse, and only a few seats."""

import os
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, FastAPI

from app.errors import add_error_handlers
from app.llm import CarefulModel, ClaudeModel, Prompt
from app.once import once


@once
def get_model() -> CarefulModel:
    address = os.environ["PRETEND_ADDRESS"]
    return CarefulModel(ClaudeModel("claude-opus-5-6", "not-a-real-key", address))


def load_model() -> Iterator[None]:
    """When the app starts. The first visitor should not wait for it (lesson 85)."""
    get_model()
    yield


app = FastAPI(
    title="Knows when to give up",
    dependencies=[Depends(load_model, scope="lifespan")],
)
add_error_handlers(app)


@app.get("/ask")
def ask(
    question: str, model: Annotated[CarefulModel, Depends(get_model)]
) -> dict[str, str]:
    messages = [{"role": "user", "content": question}]
    return {"answer": model.answer(Prompt("Be kind.", messages)).text}


@app.get("/books")
def books() -> list[str]:
    return ["Dune", "Emma", "Kim"]
