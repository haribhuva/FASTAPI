"""Step 2: DO NOT USE IN PRODUCTION. A password is saved in Git, then deleted.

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
    secret_file = Path(folder) / ".env"
    secret_file.write_text("PASSWORD=not-a-real-password\n")
    (Path(folder) / "books.txt").write_text("Dune\n")

    # The mistake: the dot means "everything here", including the password.
    git(folder, "add", ".")
    git(folder, "commit", "--quiet", "--message=Add books")

    git(folder, "rm", "--quiet", ".env")
    git(folder, "commit", "--quiet", "--message=Remove the password")

    print("Is the file still in the folder?", secret_file.exists())
    print("But the older commit still has it:")
    git(folder, "show", "HEAD~1:.env")
