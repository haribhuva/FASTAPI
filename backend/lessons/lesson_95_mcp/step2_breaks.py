"""Step 2: one mighty tool for everything. DO NOT USE IN PRODUCTION."""

import asyncio

from mcp import Client
from mcp.server import MCPServer
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.add_examples import add_examples
from app.database import Base, make_engine
from app.models import Member

# The server runs each tool in a thread of its own.
engine = make_engine(
    "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
)
server = MCPServer("Everything")


@server.tool()
def run_sql(command: str) -> list[str]:
    """Run any SQL command in the database of the library."""
    with engine.begin() as connection:
        result = connection.execute(text(command))
        return [str(tuple(row)) for row in result] if result.returns_rows else []


async def main() -> list[list[str]]:
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        add_examples(db)
        db.add(Member(name="Asha", email="asha@example.com"))
        db.commit()
    answers = []
    async with Client(server) as client:
        for command in (
            "SELECT name, email FROM members",
            "DELETE FROM books",
            "SELECT count(*) FROM books",
        ):
            answer = await client.call_tool("run_sql", {"command": command})
            answers.append(answer.structured_content["result"])
            print(f"{command}: {answers[-1]}")
    return answers


if __name__ == "__main__":
    asyncio.run(main())
