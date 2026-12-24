"""Step 3: ask all branches together, with a time limit and safe failures."""

import asyncio
import time

# How long each pretend branch needs, in seconds. West has a problem today.
SECONDS_NEEDED = {"North": 0.2, "South": 0.3, "West": 60}


async def ask_branch(name: str) -> str:
    """Pretend to ask another branch over the network."""
    await asyncio.sleep(SECONDS_NEEDED[name])
    return f"{name}: 2 copies"


async def ask_with_limit(name: str, seconds: float) -> str:
    """Ask one branch, but stop waiting after the limit."""
    try:
        async with asyncio.timeout(seconds):
            return await ask_branch(name)
    except TimeoutError:
        return f"{name}: no answer"


async def ask_all(names: list[str], seconds: float = 0.5) -> list[str]:
    """Ask all branches together. No task is left behind when this ends."""
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(ask_with_limit(name, seconds)) for name in names]
    return [task.result() for task in tasks]


async def main() -> None:
    start = time.perf_counter()
    answers = await ask_all(["North", "South", "West"])
    for answer in answers:
        print(answer)
    print(f"{time.perf_counter() - start:.1f} seconds")


if __name__ == "__main__":
    asyncio.run(main())
