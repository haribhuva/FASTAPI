"""Step 2: DO NOT USE IN PRODUCTION. Three mistakes that raise no error."""

from collections.abc import Callable


class Member:
    # The mistake: this one list belongs to the class, so every member shares it.
    borrowed: list[str] = []

    def __init__(self, name: str) -> None:
        self.name = name

    def borrow(self, title: str) -> None:
        self.borrowed.append(title)


def announce(rule: Callable[[int], int]) -> Callable[[int], int]:
    # The mistake: @wraps(rule) is missing, so the rule's own name is lost.
    def wrapper(value: int) -> int:
        print(f"Using {rule.__name__} with {value}")
        rule(value)  # The mistake: the answer is never handed back.

    return wrapper


@announce
def late_fee(days_late: int) -> int:
    return 5 * days_late


asha = Member("Asha")
ravi = Member("Ravi")
asha.borrow("Private medical guide")

print("Ravi has:", ravi.borrowed)
print("Fee:", late_fee(3))
print("The rule's name is now:", late_fee.__name__)
