"""Plant four mistakes in the app, one after another. Which tests notice them?

Your files are not changed. Everything happens in a temporary copy.
"""

import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

BACKEND = Path(__file__).parents[2]
LESSON = Path(__file__).parent.relative_to(BACKEND)

MISTAKES = {
    "one free day too many": ("days_late <= 0", "days_late <= 1"),
    "the highest fee is forgotten": (
        "min(days_late * FEE_FOR_EACH_DAY, HIGHEST_FEE)",
        "days_late * FEE_FOR_EACH_DAY",
    ),
    "six cents, not five": ("FEE_FOR_EACH_DAY = 5", "FEE_FOR_EACH_DAY = 6"),
    "a missing loan is not checked": (
        "if book_id not in store.due:",
        "if book_id == 0:",
    ),
}
FILES = {"bad tests": "step2_breaks.py", "better tests": "step3_better.py"}


def noticed_by(copy: Path, test_file: str) -> bool:
    command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]
    command.append(str(LESSON / test_file))
    result = subprocess.run(command, cwd=copy, capture_output=True, timeout=60)
    if result.returncode not in (0, 1):
        raise RuntimeError(result.stdout.decode())
    return result.returncode == 1


@contextmanager
def planted(right: str, wrong: str) -> Iterator[Path]:
    """Copy this lesson into a temporary folder, with one mistake in the app."""
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder)
        shutil.copy(BACKEND / "pyproject.toml", copy)
        shutil.copytree(BACKEND / LESSON, copy / LESSON)
        library = copy / LESSON / "library.py"
        code = library.read_text()
        assert code.count(right) == 1
        library.write_text(code.replace(right, wrong))
        yield copy


if __name__ == "__main__":
    for title, (right, wrong) in MISTAKES.items():
        print(title)
        with planted(right, wrong) as copy:
            for name, test_file in FILES.items():
                seen = "noticed" if noticed_by(copy, test_file) else "NOT noticed"
                print(f"  {name:<14}{seen}")
