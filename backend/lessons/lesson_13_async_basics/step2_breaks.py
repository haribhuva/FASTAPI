"""Step 2: DO NOT USE IN PRODUCTION. Three ways to get async wrong."""

import asyncio
import time


async def ask_branch(name: str) -> str:
    await asyncio.sleep(0.5)
    return f"{name}: 2 copies"


async def ask_and_freeze(name: str) -> str:
    # The mistake: time.sleep never gives the turn back.
    time.sleep(0.5)
    return f"{name}: 2 copies"


async def count_and_freeze() -> int:
    # The mistake: this is work, not waiting. "async def" does not make it lighter.
    total = 0
    for number in range(5_000_000):
        total += number
    return total


async def main() -> None:
    # The mistake: there is no await, so the function never runs.
    answer = ask_branch("North")
    print("Without await:", answer)

    start = time.perf_counter()
    await asyncio.gather(
        ask_and_freeze("North"), ask_and_freeze("South"), ask_and_freeze("West")
    )
    print(f"Three waits that freeze: {time.perf_counter() - start:.1f} seconds")

    start = time.perf_counter()
    await count_and_freeze()
    one = time.perf_counter() - start
    start = time.perf_counter()
    await asyncio.gather(count_and_freeze(), count_and_freeze(), count_and_freeze())
    three = time.perf_counter() - start
    print(f"Three counts take {three / one:.1f} times as long as one")


if __name__ == "__main__":
    asyncio.run(main())
