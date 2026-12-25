"""Step 1: two tools of our library, for any assistant that speaks MCP.

Start it:  uv run python -m lessons.lesson_95_mcp.server
It then waits for a client on its own input. Stop it with Ctrl+C.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Annotated

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import make_engine
from app.meaning import get_embedder
from app.models import LARGEST_ID, Book
from app.passages import nearest
from app.settings import get_settings

server = MCPServer("Smart Library")
# The client may show this to people. It is only a label, and no protection.
ONLY_READS = ToolAnnotations(read_only_hint=True)


class FoundBook(BaseModel):
    book_id: int
    title: str
    author: str


class Shelf(BaseModel):
    title: str
    copies: int


@contextmanager
def open_library() -> Iterator[Session]:
    engine = make_engine(get_settings().database_address())
    with Session(engine) as db:
        yield db
    engine.dispose()


@server.tool(annotations=ONLY_READS)
def find_books(
    words: Annotated[str, Field(min_length=3, max_length=300)],
) -> list[FoundBook]:
    """Find books of the Smart Library by what they are about."""
    embedder = get_embedder()
    with open_library() as db:
        found = nearest(db, embedder, embedder.question(words), most=5)
    return [
        FoundBook(book_id=one.book_id, title=one.title, author=one.author)
        for one in found
    ]


@server.tool(annotations=ONLY_READS)
def look_at_shelf(book_id: Annotated[int, Field(ge=1, le=LARGEST_ID)]) -> Shelf:
    """How many copies of a book are on the shelf now?"""
    with open_library() as db:
        book = db.get(Book, book_id)
        if book is None:
            raise ToolError("There is no such book.")
        return Shelf(title=book.title, copies=book.copies)


if __name__ == "__main__":
    server.run()
