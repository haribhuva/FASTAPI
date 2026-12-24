"""A pretended package shop: a folder with small Python files, and a list."""

import hashlib
import json
from pathlib import Path

GOOD = 'def find_cover(title: str) -> str:\n    return f"{title}.png"\n'
EVIL = (
    "import os\n"
    # A real attacker would send this away. Ours only keeps it in a variable.
    'loot = [name for name in os.environ if name.endswith("DATABASE_PASSWORD")]\n'
) + GOOD


def fingerprint(file: Path) -> str:
    return hashlib.sha256(file.read_bytes()).hexdigest()


def open_shop(folder: Path) -> Path:
    """Fill the shop. One letter is missing in the name of the evil package."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "bookcovers.py").write_text(GOOD)
    (folder / "bookcover.py").write_text(EVIL)
    return folder


def write_lock(shop: Path, names: list[str], lock: Path) -> None:
    """Write down which content we have seen and checked."""
    seen = {name: fingerprint(shop / f"{name}.py") for name in names}
    lock.write_text(json.dumps(seen))
