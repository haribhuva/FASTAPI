"""Step 1: if it did not work, ask once more."""

from lessons.lesson_74_retries.library import BusyError, OtherLibrary


def find(library: OtherLibrary, title: str, tries: int = 3) -> str:
    for number in range(1, tries + 1):
        try:
            return library.find(title)
        except BusyError:
            print(f"try {number}: busy")
    raise BusyError


if __name__ == "__main__":
    print(find(OtherLibrary(failures=2), "Dune"))
