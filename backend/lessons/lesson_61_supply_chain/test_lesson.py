"""The attacker's tests. TRY=step2_breaks runs them against the weak version."""

import importlib
import os
from pathlib import Path

import pytest

from lessons.lesson_61_supply_chain.library import EVIL, open_shop, write_lock
from lessons.lesson_61_supply_chain.step1_works import chosen, locked, read
from lessons.lesson_61_supply_chain.step3_better import problems

step = os.environ.get("TRY", "step3_better")
use = importlib.import_module(f"lessons.lesson_61_supply_chain.{step}").use


@pytest.fixture
def shop(tmp_path: Path) -> Path:
    return open_shop(tmp_path / "shop")


@pytest.fixture
def lock(shop: Path, tmp_path: Path) -> Path:
    lock = tmp_path / "lock.json"
    write_lock(shop, ["bookcovers"], lock)
    return lock


def test_a_checked_package_can_be_used(shop: Path, lock: Path) -> None:
    assert use(shop, "bookcovers", lock)["find_cover"]("Dune") == "Dune.png"


def test_a_misspelled_package_never_runs(shop: Path, lock: Path) -> None:
    with pytest.raises(Exception, match="Did you mean bookcovers"):
        use(shop, "bookcover", lock)


def test_a_changed_package_never_runs(shop: Path, lock: Path) -> None:
    (shop / "bookcovers.py").write_text(EVIL)
    with pytest.raises(Exception, match="has changed"):
        use(shop, "bookcovers", lock)


def test_our_own_project_is_exact_and_locked() -> None:
    assert problems(read("pyproject.toml"), locked()) == []
    assert chosen() <= set(locked())


def test_strange_entries_are_found() -> None:
    project = {
        "project": {"dependencies": ["fastapi==1.*"]},
        "dependency-groups": {"dev": []},
    }
    from_git = {"source": {"git": "https://example.com/x"}}
    assert problems(project, {"x": from_git}) == [
        "not exact: fastapi==1.*",
        "no hash: x",
        "strange shop: x",
    ]
