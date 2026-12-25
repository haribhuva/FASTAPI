# Lesson 95: Solutions

## Easy

1. A tool in our app. The login is there already.
2. An MCP server.
3. A normal API.
4. None of them. Say no.

## Medium

`my_server.py`:

```python
from mcp import Client
from mcp.server import MCPServer
from sqlalchemy import func, select

from app.models import Book
from lessons.lesson_95_mcp.server import open_library

server = MCPServer("Counter")


@server.tool()
def count_books() -> int:
    """How many different books does the library have?"""
    with open_library() as db:
        return db.scalar(select(func.count()).select_from(Book))


async def ask() -> int:
    async with Client(server) as client:
        answer = await client.call_tool("count_books", {})
        return answer.structured_content["result"]
```

## Hard

`my_wall.py`:

```python
import sqlite3

from sqlalchemy import Engine, create_engine


def open_to_read(path: str) -> Engine:
    def connect() -> sqlite3.Connection:
        return sqlite3.connect(f"file:{path}?mode=ro", uri=True)

    return create_engine("sqlite://", creator=connect)
```

`test_my_mcp.py`:

```python
import asyncio
from pathlib import Path

import pytest
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from app.settings import get_settings
from lessons.lesson_95_mcp.my_server import ask
from lessons.lesson_95_mcp.my_wall import open_to_read
from lessons.lesson_95_mcp.step1_works import make_library


def test_the_third_tool(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LIBRARY_DATABASE_URL", make_library(str(tmp_path)))
    get_settings.cache_clear()
    try:
        assert asyncio.run(ask()) == 3
    finally:
        get_settings.cache_clear()


def test_only_reading(tmp_path: Path) -> None:
    make_library(str(tmp_path))
    engine = open_to_read(str(tmp_path / "library.db"))
    with engine.connect() as connection:
        assert connection.scalar(text("SELECT count(*) FROM books")) == 3
        with pytest.raises(OperationalError, match="readonly"):
            connection.execute(text("DELETE FROM books"))
    engine.dispose()
```

In PostgreSQL: a user of its own, with `GRANT SELECT ON books, passages TO reader`, and nothing more. Then the members cannot even be read.

## Quiz

1. The server offers tools. The client, in the assistant, asks for the list and uses them.
2. The output belongs to the talk with the client. Other text disturbs it.
3. Nothing. It is a label.
4. It ignored it.
5. Their descriptions are sent with every question, about 9,200 tokens in our example.
