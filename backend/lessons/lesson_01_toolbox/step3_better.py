"""Step 3: name the bad value, so that staff can correct it."""


def count_pages(page_counts: list[str]) -> int:
    total = 0
    for position, pages in enumerate(page_counts, start=1):
        try:
            total = total + int(pages)
        except ValueError as error:
            # Skipping the book would give a wrong total that looks right.
            message = f"Book {position}: '{pages}' is not a whole number of pages"
            raise ValueError(message) from error
    return total


if __name__ == "__main__":
    typed_by_staff = ["310", "288", "three hundred"]
    print("Counting pages...")
    try:
        print("Total pages:", count_pages(typed_by_staff))
    except ValueError as problem:
        print("Please correct the list.", problem)
