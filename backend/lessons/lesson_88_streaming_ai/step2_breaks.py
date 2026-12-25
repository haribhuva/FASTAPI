"""Step 2: a stream that hides its problems. DO NOT USE IN PRODUCTION."""

from collections.abc import Iterator

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

from app.errors import AiNotReadyError
from app.llm import Reply
from lessons.lesson_88_streaming_ai.library import get_model, make_prompt

get_model()
app = FastAPI(title="Hides its problems")


@app.get("/whole")
def whole(question: str) -> dict[str, str]:
    """No stream at all. The visitor looks at an empty page."""
    return {"answer": get_model().answer(make_prompt(question)).text}


@app.get("/ask")
def ask(question: str) -> StreamingResponse:
    def pieces() -> Iterator[str]:
        try:
            for piece in get_model().stream(make_prompt(question)):
                if not isinstance(piece, Reply):
                    yield piece
        except AiNotReadyError:
            return  # it looks exactly like the end of a good answer

    return StreamingResponse(pieces(), media_type="text/plain")
