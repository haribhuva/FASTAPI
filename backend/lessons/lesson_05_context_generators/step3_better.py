"""Step 3: the room is always unlocked, even after a crash."""

from collections.abc import Iterator
from contextlib import contextmanager


class ReadingRoom:
    def __init__(self) -> None:
        self.locked = False

    def lock(self) -> None:
        if self.locked:
            raise RuntimeError("The room is still locked by somebody else")
        self.locked = True

    def unlock(self) -> None:
        self.locked = False


@contextmanager
def use_room(room: ReadingRoom) -> Iterator[None]:
    room.lock()
    try:
        yield
    finally:
        # `finally` runs after success and after a crash.
        room.unlock()


def count_pages(room: ReadingRoom, pages: str) -> int:
    with use_room(room):
        return int(pages)


if __name__ == "__main__":
    room = ReadingRoom()
    for visitor, pages in [("Asha", "310"), ("Ravi", "many"), ("Meera", "288")]:
        try:
            print(visitor, "counted", count_pages(room, pages))
        except (ValueError, RuntimeError) as problem:
            print(visitor, "failed:", problem)
