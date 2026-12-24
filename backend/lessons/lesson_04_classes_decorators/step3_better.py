"""Step 3: each member owns their list, and one decorator fits any function."""

from collections.abc import Callable
from dataclasses import dataclass, field
from functools import wraps


@dataclass
class Member:
    """One library member and the books they have borrowed."""

    name: str
    # default_factory makes a NEW list for each member, so nothing is shared.
    borrowed: list[str] = field(default_factory=list)

    def borrow(self, title: str) -> None:
        self.borrowed.append(title)


def announce[**P, R](rule: Callable[P, R]) -> Callable[P, R]:
    """Wrap any function so that every use of it is shown."""

    @wraps(rule)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print(f"Using {rule.__name__}")
        return rule(*args, **kwargs)

    return wrapper


@announce
def late_fee(days_late: int) -> int:
    return 5 * days_late


@announce
def book_label(title: str, author: str) -> str:
    return f"{title} by {author}"


if __name__ == "__main__":
    asha = Member("Asha")
    ravi = Member("Ravi")
    asha.borrow("Private medical guide")
    print(asha)
    print(ravi)
    print("Fee:", late_fee(3))
    print("Label:", book_label("Emma", author="Jane Austen"))
    print("The rule's name is still:", late_fee.__name__)
