"""Step 2: DO NOT USE IN PRODUCTION. No end, wrong errors, and a stubborn crowd."""

import time

from lessons.lesson_74_retries.library import OtherLibrary, WeakServer


def find_at_any_price(library: OtherLibrary, title: str) -> str | None:
    """The mistake: every error is repeated, also those that will never change."""
    for _ in range(5):
        try:
            return library.find(title)
        except Exception:  # noqa: BLE001, S112
            continue
    return None


if __name__ == "__main__":
    start = time.perf_counter()
    OtherLibrary(seconds=1.0).find("Dune")
    print(f"no time limit: we waited {time.perf_counter() - start:.1f} s")

    library = OtherLibrary()
    find_at_any_price(library, "Atlantis")
    print("a book that does not exist, asked:", library.asked, "times")

    stubborn = [[0.5] * 5 for _ in range(200)]
    asked, served, most = WeakServer().play(200, stubborn)
    print(f"200 visitors, the same wait: {asked} requests, {served} served")
    print(f"at the busiest moment: {most} at once")
