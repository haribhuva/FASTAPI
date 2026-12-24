"""Step 1: two small functions that answer the front desk's questions."""

FEE_PER_DAY = 5


def late_fee(days_late: int) -> int:
    """Return the fee, in rupees, for a book that is late."""
    return FEE_PER_DAY * days_late


def find_book(books: list[dict[str, str]], isbn: str) -> dict[str, str] | None:
    """Look at each book in turn until the ISBN matches."""
    for book in books:
        if book["isbn"] == isbn:
            return book
    return None


if __name__ == "__main__":
    shelf = [
        {"isbn": "111", "title": "Dune"},
        {"isbn": "222", "title": "Emma"},
    ]
    print("Fee for 3 days:", late_fee(3))
    print("Book 222:", find_book(shelf, "222"))
    print("Book 999:", find_book(shelf, "999"))
