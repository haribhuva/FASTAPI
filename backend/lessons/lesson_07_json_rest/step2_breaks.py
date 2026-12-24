"""Step 2: DO NOT USE IN PRODUCTION. JSON glued by hand, and a false "OK"."""

import json

BOOKS = {1: 'The "Little" Prince'}


def get_book(book_id: int) -> tuple[int, str]:
    """Return a status code and a body."""
    if book_id not in BOOKS:
        return 200, '{"message": "no such book"}'  # The mistake: 200 means success.
    return 200, '{"title": "' + BOOKS[book_id] + '"}'  # The mistake: glued by hand.


status, body = get_book(1)
print("Book 1:", status, body)
try:
    json.loads(body)
except json.JSONDecodeError as problem:
    print("The client cannot read it:", problem)

status, body = get_book(99)
print("Book 99:", status, body)
if status == 200:
    print("The client believes it worked, and tells the member to come and collect it.")
