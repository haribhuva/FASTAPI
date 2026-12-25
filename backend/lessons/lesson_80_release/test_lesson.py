"""These tests check the claims of lesson 80. They need no Docker."""

import os
import re
import subprocess
from pathlib import Path

from lessons.lesson_80_release import step1_works, step2_breaks, step3_better
from lessons.lesson_80_release.library import BACKEND

FAKE_DOCKER = """#!/usr/bin/env bash
echo "$*" >> "$NOTES"
case "$*" in
  *"ps --all --quiet app")
    printf 'old1\\nold2\\n'
    if grep --quiet " up " "$NOTES"; then printf 'new1\\nnew2\\n'; fi ;;
  inspect*) echo old-image ;;
  *" up "*) exit "$UP_FAILS" ;;
esac
"""


def test_nothing_happens_after_a_failed_check() -> None:
    assert step1_works.run_chain(step1_works.CHECKS) == ["style"]


def test_stop_then_start_loses_visitors() -> None:
    assert step2_breaks.play("2", port=8840).get("nobody there", 0) > 0


def test_side_by_side_loses_nobody() -> None:
    worked, answers = step3_better.play("2", port=8842)
    assert worked
    assert set(answers) == {"1", "2"}


def test_a_broken_version_never_meets_a_visitor() -> None:
    worked, answers = step3_better.play("broken", port=8844, patience=1)
    assert not worked
    assert set(answers) == {"1"}


def run_release(folder: Path, up_fails: int, **more: str) -> tuple[int, list[str]]:
    """Run deploy/release.sh with a docker that only writes down what it is told."""
    docker = folder / "docker"
    docker.write_text(FAKE_DOCKER)
    docker.chmod(0o755)
    notes = folder / "notes"
    path = f"{folder}:{os.environ['PATH']}"
    result = subprocess.run(
        ["bash", "deploy/release.sh"],
        cwd=BACKEND,
        env={"PATH": path, "NOTES": str(notes), "UP_FAILS": str(up_fails), **more},
        capture_output=True,
        check=False,
    )
    lines = [
        line.split("--profile app ")[-1] for line in notes.read_text().splitlines()
    ]
    return result.returncode, lines


def test_our_release_removes_the_old_copies_last(tmp_path: Path) -> None:
    code, lines = run_release(tmp_path, up_fails=0)
    assert code == 0
    assert lines[2:4] == ["build app", "run --rm migrate"]
    assert "--scale app=4" in lines[4]
    assert lines[5] == "up --detach --no-deps worker"
    assert lines[6:] == ["stop old1", "rm old1", "stop old2", "rm old2"]


def test_our_release_keeps_the_old_copies_if_the_new_ones_are_sick(
    tmp_path: Path,
) -> None:
    code, lines = run_release(tmp_path, up_fails=1)
    assert code == 1
    assert lines[-3:-1] == ["rm --force new1", "rm --force new2"]
    assert lines[-1] == "tag old-image smart-library"
    assert not [line for line in lines if line.startswith(("stop", "rm old"))]


def test_going_back_does_not_touch_the_tables(tmp_path: Path) -> None:
    code, lines = run_release(tmp_path, up_fails=0, BACK="1", COPIES="3")
    assert code == 0
    assert "run --rm migrate" not in lines
    assert "--scale app=5" in lines[3]


def test_every_foreign_action_has_an_exact_number() -> None:
    text = (BACKEND / "deploy" / "github-checks.yml").read_text()
    used = re.findall(r"uses: (\S+)", text)
    assert used
    assert all(re.fullmatch(r"[\w/-]+@[0-9a-f]{40}", one) for one in used)
