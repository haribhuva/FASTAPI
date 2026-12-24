"""Step 2: DO NOT USE IN PRODUCTION. This function accepts nonsense quietly."""

FEE_PER_DAY = 5


def late_fee(days_late: int) -> int:
    return FEE_PER_DAY * days_late


# Text typed into a form arrives as text, even when it looks like a number.
print("Fee for 3 days, typed into a form:", late_fee("3"))
print("Fee for -10 days:", late_fee(-10))
