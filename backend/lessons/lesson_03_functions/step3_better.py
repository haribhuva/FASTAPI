"""Step 3: refuse nonsense, and find books without searching every shelf."""

FEE_PER_DAY = 5


def late_fee(days_late: int) -> int:
    """Return the fee, in rupees, for a book that is late."""
    # Python does not enforce type hints, so we check at the point of use.
    if not isinstance(days_late, int):
        raise TypeError(f"days_late must be a whole number, not {days_late!r}")
    if days_late < 0:
        raise ValueError(f"days_late cannot be negative, but it was {days_late}")
    return FEE_PER_DAY * days_late


def build_catalogue(books: list[dict[str, str]]) -> dict[str, dict[str, str]]:
    """Arrange the books by ISBN once, so that each later search is direct."""
    catalogue = {}
    for book in books:
        catalogue[book["isbn"]] = book
    return catalogue


if __name__ == "__main__":
    print("Fee for 3 days:", late_fee(3))
    for bad_value in ["3", -10]:
        try:
            print(late_fee(bad_value))
        except (TypeError, ValueError) as problem:
            print("Refused:", problem)

    catalogue = build_catalogue([{"isbn": "222", "title": "Emma"}])
    print("Book 222:", catalogue.get("222"))
    print("Book 999:", catalogue.get("999"))
