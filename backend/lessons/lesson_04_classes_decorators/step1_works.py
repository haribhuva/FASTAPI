"""Step 1: a class for members, and a decorator that shows each use."""

from collections.abc import Callable
from functools import wraps


class Member:
    """One library member and the books they have borrowed."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.borrowed: list[str] = []

    def borrow(self, title: str) -> None:
        self.borrowed.append(title)


def announce(rule: Callable[[int], int]) -> Callable[[int], int]:
    """Wrap a rule so that every use of it is shown."""

    @wraps(rule)
    def wrapper(value: int) -> int:
        print(f"Using {rule.__name__} with {value}")
        return rule(value)

    return wrapper


@announce
def late_fee(days_late: int) -> int:
    return 5 * days_late


if __name__ == "__main__":
    asha = Member("Asha")
    ravi = Member("Ravi")
    asha.borrow("Dune")
    print("Asha has:", asha.borrowed)
    print("Ravi has:", ravi.borrowed)
    print("Fee:", late_fee(3))
