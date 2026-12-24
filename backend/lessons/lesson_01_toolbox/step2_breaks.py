"""Step 2: DO NOT USE IN PRODUCTION. This program crashes on purpose."""


def count_pages(page_counts: list[str]) -> int:
    total = 0
    for pages in page_counts:
        total = total + int(pages)
    return total


# People typed these into a form, so one of them is not written as a number.
typed_by_staff = ["310", "288", "three hundred"]

print("Counting pages...")
print("Total pages:", count_pages(typed_by_staff))
