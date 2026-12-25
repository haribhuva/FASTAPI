"""What do tools cost before anybody uses them? The model reads all descriptions."""

import asyncio

from mcp import Client

from lessons.lesson_95_mcp.server import server

LETTERS_IN_A_TOKEN = 4


async def tokens_of_tools() -> int:
    async with Client(server) as client:
        tools = (await client.list_tools()).tools
    # The provider gets the name, the description and the shape of the inputs.
    letters = sum(
        len(f"{tool.name}{tool.description}{tool.input_schema}") for tool in tools
    )
    return letters // LETTERS_IN_A_TOKEN // len(tools)


if __name__ == "__main__":
    each = asyncio.run(tokens_of_tools())
    for count in (2, 20, 200):
        print(f"{count:3} tools: about {each * count:6,} tokens in every question")
