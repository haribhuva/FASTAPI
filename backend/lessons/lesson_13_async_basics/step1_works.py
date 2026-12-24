"""Step 1: ask three branches for a book, first in turn and then together."""

import asyncio
import time


async def ask_branch(name: str) -> str:
    """Pretend to ask another branch. The answer takes half a second."""
    print(f"  ask {name}")
    await asyncio.sleep(0.5)
    print(f"  answer from {name}")
    return f"{name}: 2 copies"


async def ask_in_turn() -> list[str]:
    north = await ask_branch("North")
    south = await ask_branch("South")
    west = await ask_branch("West")
    return [north, south, west]


async def ask_together() -> list[str]:
    return await asyncio.gather(
        ask_branch("North"),
        ask_branch("South"),
        ask_branch("West"),
    )


async def main() -> None:
    print("In turn:")
    start = time.perf_counter()
    await ask_in_turn()
    print(f"  {time.perf_counter() - start:.1f} seconds")

    print("Together:")
    start = time.perf_counter()
    answers = await ask_together()
    print(f"  {time.perf_counter() - start:.1f} seconds")
    print(answers)


if __name__ == "__main__":
    asyncio.run(main())
