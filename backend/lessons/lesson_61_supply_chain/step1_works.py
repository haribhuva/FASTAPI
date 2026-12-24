"""Step 1: what do we really use? Read our own uv.lock."""

import tomllib
from pathlib import Path

ROOT = Path(__file__).parents[2]


def read(name: str) -> dict:
    return tomllib.loads((ROOT / name).read_text())


def chosen() -> set[str]:
    """The packages that we chose ourselves."""
    project = read("pyproject.toml")
    lines = project["project"]["dependencies"] + project["dependency-groups"]["dev"]
    return {line.split("==")[0].split("[")[0] for line in lines}


def locked() -> dict[str, dict]:
    """All packages in the lock file, without our own project."""
    return {
        package["name"]: package
        for package in read("uv.lock")["package"]
        if package["name"] != "smart-library"
    }


if __name__ == "__main__":
    packages = locked()
    print("chosen by us:", len(chosen()))
    print("in the lock: ", len(packages))
    print("came along:  ", ", ".join(sorted(set(packages) - chosen())))
