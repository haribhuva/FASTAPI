"""Step 3: only known names, and only the content that we have checked."""

import json
import runpy
import tempfile
from difflib import get_close_matches
from pathlib import Path

from lessons.lesson_61_supply_chain.library import (
    EVIL,
    fingerprint,
    open_shop,
    write_lock,
)
from lessons.lesson_61_supply_chain.step1_works import locked, read


class RefusedPackageError(Exception):
    pass


def use(shop: Path, name: str, lock: Path) -> dict:
    """Compare before anything runs."""
    known = json.loads(lock.read_text()) if lock.exists() else {}
    if name not in known:
        similar = get_close_matches(name, known, n=1)
        hint = f" Did you mean {similar[0]}?" if similar else ""
        raise RefusedPackageError(f"{name} is not in the list.{hint}")
    file = shop / f"{name}.py"
    if fingerprint(file) != known[name]:
        raise RefusedPackageError(f"{name} has changed since we checked it")
    return runpy.run_path(str(file))


def problems(project: dict, packages: dict[str, dict]) -> list[str]:
    """Look at a project: is everything exact, and has everything a hash?"""
    lines = project["project"]["dependencies"] + project["dependency-groups"]["dev"]
    found = [f"not exact: {line}" for line in lines if "==" not in line or "*" in line]
    for name, package in packages.items():
        files = [*package.get("wheels", []), package.get("sdist")]
        hashes = [file["hash"] for file in files if file]
        if not hashes or not all(one.startswith("sha256:") for one in hashes):
            found.append(f"no hash: {name}")
        if package["source"].get("registry") != "https://pypi.org/simple":
            found.append(f"strange shop: {name}")
    return found


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        shop, lock = open_shop(Path(folder) / "shop"), Path(folder) / "lock.json"
        write_lock(shop, ["bookcovers"], lock)
        print(use(shop, "bookcovers", lock)["find_cover"]("Dune"))
        (shop / "bookcovers.py").write_text(EVIL)
        for name in ("bookcover", "bookcovers"):
            try:
                use(shop, name, lock)
            except RefusedPackageError as error:
                print("refused:", error)
    ours = problems(read("pyproject.toml"), locked())
    print("problems in our own project:", ours)
