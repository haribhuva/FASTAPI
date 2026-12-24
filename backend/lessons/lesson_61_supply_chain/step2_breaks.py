"""Step 2: DO NOT USE IN PRODUCTION. Install by name, and look at nothing."""

import os
import runpy
import tempfile
from pathlib import Path

from lessons.lesson_61_supply_chain.library import EVIL, open_shop


def use(shop: Path, name: str, lock: Path) -> dict:
    """Load a package. Its code runs at once, with all of our rights."""
    return runpy.run_path(str(shop / f"{name}.py"))


if __name__ == "__main__":
    os.environ.setdefault("LIBRARY_DATABASE_PASSWORD", "only-an-example")
    with tempfile.TemporaryDirectory() as folder:
        shop = open_shop(Path(folder))
        for name in ("bookcovers", "bookcover"):
            package = use(shop, name, shop / "lock.json")
            print(f"{name:10} {package['find_cover']('Dune')} {package.get('loot')}")
        (shop / "bookcovers.py").write_text(EVIL)
        package = use(shop, "bookcovers", shop / "lock.json")
        print("the right name, a week later:", package.get("loot"))
