"""What does the seal cost? Run: uv run python -m lessons.lesson_66_integrity.measure"""

import timeit

from lessons.lesson_66_integrity.step3_better import Books, make_seal

if __name__ == "__main__":
    books = [{"title": f"Book {n}", "copies": 1} for n in range(20_000)]
    parcel = Books.dump_json(Books.validate_python(books))
    print(f"{len(parcel):,} bytes")
    for name, job in (
        ("seal", lambda: make_seal(parcel)),
        ("read and check", lambda: Books.validate_json(parcel)),
    ):
        best = min(timeit.repeat(job, number=20, repeat=5)) / 20
        print(f"{name:15} {best * 1000:6.2f} ms")
