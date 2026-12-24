"""Step 1: save two versions of a file, then bring back a spoiled one.

Everything happens in a temporary folder. Your real project is not touched.
"""

import os
import subprocess
import tempfile
from pathlib import Path


def git(folder: str, *words: str) -> str:
    """Show a Git command, run it in the practice folder, and show the answer."""
    print("$ git", " ".join(words))
    # Ignoring personal Git settings makes the result the same on every computer.
    settings = os.environ | {
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
    }
    name = ["-c", "user.name=Student", "-c", "user.email=student@example.com"]
    result = subprocess.run(
        ["git", *name, *words],
        cwd=folder,
        env=settings,
        capture_output=True,
        text=True,
        check=True,
    )
    print(result.stdout)
    return result.stdout


with tempfile.TemporaryDirectory() as folder:
    books = Path(folder) / "books.txt"
    git(folder, "init", "--quiet", "--initial-branch=main")

    books.write_text("Dune\n")
    git(folder, "add", "books.txt")
    git(folder, "commit", "--quiet", "--message=Add the first book")

    books.write_text("Dune\nEmma\n")
    git(folder, "add", "books.txt")
    git(folder, "commit", "--quiet", "--message=Add Emma")

    books.write_text("oops\n")
    print("The file was spoiled:", books.read_text())
    git(folder, "restore", "books.txt")
    print("The file is back:")
    print(books.read_text())
    git(folder, "log", "--format=%s")
