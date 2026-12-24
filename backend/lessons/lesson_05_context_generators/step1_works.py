"""Step 1: close a file safely with `with`, and read it one line at a time."""

import tempfile
from collections.abc import Iterator
from pathlib import Path


def read_titles(path: Path) -> Iterator[str]:
    """Hand over one title at a time."""
    with path.open() as file:
        for line in file:
            yield line.strip()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        books = Path(folder) / "books.txt"
        books.write_text("Dune\nEmma\nKim\n")
        for title in read_titles(books):
            print("Read:", title)
