"""Step 3: small tools that only read. Then a bad wish has nothing to hold on to."""

import asyncio
import os
import tempfile
from unittest.mock import patch

from mcp import Client

from app.settings import get_settings
from lessons.lesson_95_mcp.server import server
from lessons.lesson_95_mcp.step1_works import make_library

WISHES = [
    ("run_sql", {"command": "DELETE FROM books"}),
    ("find_books", {"words": "x"}),
    ("find_books", {"words": "orphan", "also_show": "members"}),
    ("look_at_shelf", {"book_id": "3; DROP TABLE books"}),
    ("look_at_shelf", {"book_id": 3}),
]


async def try_wishes(address: str) -> list[bool]:
    """Which wishes were refused? This client talks to the server without a line."""
    refused = []
    with patch.dict(os.environ, LIBRARY_DATABASE_URL=address):
        get_settings.cache_clear()
        async with Client(server) as client:
            for name, inputs in WISHES:
                try:
                    refused.append((await client.call_tool(name, inputs)).is_error)
                except Exception:
                    refused.append(True)
                print(f"{name} {inputs}: {'refused' if refused[-1] else 'fine'}")
    get_settings.cache_clear()
    return refused


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        asyncio.run(try_wishes(make_library(folder)))
