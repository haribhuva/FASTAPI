"""Step 2: DO NOT USE IN PRODUCTION. A crash leaves the reading room locked."""


class ReadingRoom:
    def __init__(self) -> None:
        self.locked = False

    def lock(self) -> None:
        if self.locked:
            raise RuntimeError("The room is still locked by somebody else")
        self.locked = True

    def unlock(self) -> None:
        self.locked = False


def count_pages(room: ReadingRoom, pages: str) -> int:
    room.lock()
    total = int(pages)  # If this fails, the next line never runs.
    room.unlock()
    return total


room = ReadingRoom()
for visitor, pages in [("Asha", "310"), ("Ravi", "many"), ("Meera", "288")]:
    try:
        print(visitor, "counted", count_pages(room, pages))
    except (ValueError, RuntimeError) as problem:
        print(visitor, "failed:", problem)
