"""Step 3: the first piece decides about the status, and every end has a name."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.sse import EventSourceResponse, ServerSentEvent

from app.errors import AiNotReadyError, add_error_handlers
from app.llm import Reply
from lessons.lesson_88_streaming_ai.library import get_model, make_prompt

get_model()
app = FastAPI(title="Says how it ended")
add_error_handlers(app)

Pieces = Iterator[str | Reply]


def first_pieces(question: str) -> Iterator[Pieces]:
    """Wait for the first piece. Until then, we can still answer with 503."""
    pieces = get_model().stream(make_prompt(question))
    first = next(pieces)

    def all_pieces() -> Pieces:
        yield first
        yield from pieces

    try:
        yield all_pieces()
    finally:
        pieces.close()  # the visitor may have left. Then the model must stop, too


@app.get("/ask", response_class=EventSourceResponse)
def ask(pieces: Annotated[Pieces, Depends(first_pieces)]) -> Iterator[ServerSentEvent]:
    try:
        for piece in pieces:
            if isinstance(piece, Reply):
                yield ServerSentEvent(event="end", data={"stopped": piece.stopped})
            else:
                yield ServerSentEvent(event="piece", data=piece)
    except AiNotReadyError as error:
        yield ServerSentEvent(event="problem", data={"code": error.code})
