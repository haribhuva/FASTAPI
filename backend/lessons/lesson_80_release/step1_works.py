"""Step 1: a chain of checks. The first one that fails stops everything."""

import subprocess
import sys

CHECKS = [
    ("style", ["-c", "print('style is fine')"]),
    ("tests", ["-c", "assert 1 + 1 == 3"]),
    ("release", ["-c", "print('RELEASED')"]),
]


def run_chain(checks: list[tuple[str, list[str]]]) -> list[str]:
    """Return the names of the steps that succeeded."""
    done = []
    for name, command in checks:
        result = subprocess.run(
            [sys.executable, *command], capture_output=True, text=True, check=False
        )
        if result.returncode != 0:
            print(f"{name}: failed. We stop here")
            return done
        print(f"{name}: {result.stdout.strip() or 'ok'}")
        done.append(name)
    return done


if __name__ == "__main__":
    run_chain(CHECKS)
