"""Step 1: which lines of a Dockerfile run again after a change?"""

from pathlib import Path

from lessons.lesson_78_docker.library import GOOD, instructions


def last_box(dockerfile: Path) -> list[tuple[str, str]]:
    """Only the lines from the last FROM on. This is what you deliver."""
    lines = instructions(dockerfile)
    begins = max(n for n, (word, _) in enumerate(lines) if word == "FROM")
    return lines[begins:]


def touches(line: tuple[str, str], changed: str) -> bool:
    """Does this line copy the changed file from our folder?"""
    word, rest = line
    if word not in {"COPY", "ADD"} or "--from=" in rest:
        return False
    *sources, _ = rest.split()
    return any(s == "." or changed == s or changed.startswith(s + "/") for s in sources)


def runs_again(lines: list[tuple[str, str]], changed: str) -> list[str]:
    """The first touched line runs again, and everything below it."""
    for number, line in enumerate(lines):
        if touches(line, changed):
            return [f"{word} {rest}"[:60] for word, rest in lines[number:]]
    return []


if __name__ == "__main__":
    lines = instructions(GOOD)
    second = lines.index(last_box(GOOD)[0], 1)
    for changed in ("app/books.py", "uv.lock"):
        print("after a change in", changed)
        for box in (lines[:second], lines[second:]):
            for line in runs_again(box, changed):
                print("  ", line)
