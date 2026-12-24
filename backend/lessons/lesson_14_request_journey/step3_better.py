"""Step 3: FastAPI does the hard parts. A small wrapper shows the journey."""

import threading
from typing import Annotated

from fastapi import FastAPI
from pydantic import AfterValidator, BaseModel, Field


def show(text: str) -> None:
    """Print a step of the journey, and the thread that is doing it."""
    thread = threading.current_thread()
    where = "event loop" if thread is threading.main_thread() else "helper thread"
    print(f"{text:<42} [{where}]")


def show_title(title: str) -> str:
    show("3. Pydantic checks the title")
    return title


class NewBook(BaseModel):
    title: Annotated[str, Field(min_length=1), AfterValidator(show_title)]
    pages: Annotated[int, Field(ge=1)]


class PublicBook(BaseModel):
    id: int
    title: str


library = FastAPI(title="The journey")


@library.post("/books", status_code=201)
def add_book(new_book: NewBook) -> PublicBook:
    """Add a book."""
    show("4. Our function runs")
    return PublicBook(id=1, title=new_book.title)


async def app(scope, receive, send) -> None:  # noqa: ANN001
    """Stand between Uvicorn and FastAPI, and print what passes."""
    if scope["type"] != "http":
        await library(scope, receive, send)
        return

    async def receive_and_show() -> dict:
        message = await receive()
        if message["type"] == "http.request":
            show(f"2. A piece of the body: {len(message['body'])} bytes")
        return message

    async def send_and_show(message: dict) -> None:
        if message["type"] == "http.response.start":
            show(f"5. The answer starts: status {message['status']}")
        else:
            show(f"6. The body of the answer: {len(message['body'])} bytes")
        await send(message)

    show(f"1. Uvicorn calls us: {scope['method']} {scope['path']}")
    await library(scope, receive_and_show, send_and_show)
