"""Step 3: tell Git to ignore the secret file before the first commit.

Everything happens in a temporary folder. The password is not real.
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
    git(folder, "init", "--quiet", "--initial-branch=main")
    (Path(folder) / ".env").write_text("PASSWORD=not-a-real-password\n")
    (Path(folder) / "books.txt").write_text("Dune\n")
    (Path(folder) / ".gitignore").write_text(".env\n")

    git(folder, "status", "--short")
    # Naming files is the second safety net, in case .gitignore misses something.
    git(folder, "add", "books.txt", ".gitignore")
    git(folder, "diff", "--cached", "--name-only")
    git(folder, "commit", "--quiet", "--message=Add books")

    print("Every file in this commit:")
    git(folder, "ls-tree", "--name-only", "HEAD")
