"""Step 1: a client asks what the server can do, and uses it.

The server runs as a program of its own, just as an assistant would start it.
"""

import asyncio
import os
import sys
import tempfile

from mcp import Client, StdioServerParameters, stdio_client
from sqlalchemy.orm import Session

from app.add_examples import add_examples
from app.database import Base, make_engine
from app.read_books import read_all


def make_library(folder: str) -> str:
    """A small file with three books. Return its address."""
    address = f"sqlite:///{folder}/library.db"
    engine = make_engine(address)
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        add_examples(db)
        read_all(db)
    engine.dispose()
    return address


async def main(address: str) -> None:
    program = StdioServerParameters(
        command=sys.executable,
        args=["-m", "lessons.lesson_95_mcp.server"],
        # The server gets only what we give it here, and a few harmless things.
        env={"LIBRARY_DATABASE_URL": address, "PATH": os.environ["PATH"]},
    )
    async with Client(stdio_client(program)) as client:
        for tool in (await client.list_tools()).tools:
            print(f"{tool.name}: {tool.description}")
        words = {"words": "an orphan in India"}
        found = await client.call_tool("find_books", words)
        print(found.structured_content)
        shelf = await client.call_tool("look_at_shelf", {"book_id": 3})
        print(shelf.structured_content)
        missing = await client.call_tool("look_at_shelf", {"book_id": 99})
        print(missing.is_error, missing.content[0].text)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        asyncio.run(main(make_library(folder)))
