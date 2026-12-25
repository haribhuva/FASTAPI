"""A morning in the library, and a guard who looks after four copies of the app."""

from collections.abc import Callable
from dataclasses import dataclass

# (request, method, path, status, milliseconds)
Visit = tuple[str, str, str, int, float]

VISITS: list[Visit] = [
    ("a1", "GET", "/books", 200, 12.5),
    ("a2", "GET", "/books/500", 404, 3.1),
    ("a3", "POST", "/loans", 500, 48.0),
    ("a4", "GET", "/books", 200, 1500.2),
    ("a5", "GET", "/loans", 500, 51.3),
]


class Database:
    def __init__(self) -> None:
        self.well = True


@dataclass
class Copy:
    """One running copy of the app."""

    database: Database
    starts: int = 1


class Guard:
    """Like the programs that look after containers.

    alive() is False: throw the copy away, and start a new one.
    ready() is False: leave it alone, but send it no visitors.
    """

    def __init__(
        self,
        copies: list[Copy],
        alive: Callable[[Copy], bool],
        ready: Callable[[Copy], bool],
    ) -> None:
        self.copies = copies
        self.alive = alive
        self.ready = ready

    def look(self) -> int:
        """One round. Return how many copies get visitors now."""
        for copy in self.copies:
            if not self.alive(copy):
                copy.starts += 1
        return sum(self.ready(copy) for copy in self.copies)
