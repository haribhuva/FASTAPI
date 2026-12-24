"""Proves the claims made in lesson 21. All files go into a temporary folder."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from lessons.lesson_21_uploads import step1_works, step2_breaks, step3_better

works = TestClient(step1_works.app)
broken = TestClient(step2_breaks.app)
better = TestClient(step3_better.app)

PICTURE = step3_better.PNG_START + b"a very small picture"
COVERS = Path("practice/uploads/covers")


@pytest.fixture(autouse=True)
def work_in_an_empty_folder(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)


def files(name: str, content: bytes) -> dict[str, tuple[str, bytes, str]]:
    return {"cover": (name, content, "image/png")}


def saved_files() -> list[Path]:
    return [place for place in Path().rglob("*") if place.is_file()]


def test_a_file_arrives_with_its_claims() -> None:
    answer = works.post("/covers", files=files("dune.png", b"12345")).json()
    assert answer == {"name": "dune.png", "type": "image/png", "bytes": 5}


def test_the_broken_version_writes_outside_its_folder() -> None:
    broken.post("/covers", files=files("../settings.txt", PICTURE))
    assert saved_files() == [Path("practice/uploads/settings.txt")]


def test_the_broken_version_loses_the_first_of_two_files() -> None:
    broken.post("/covers", files=files("dune.png", PICTURE))
    broken.post("/covers", files=files("dune.png", b"not a picture"))
    assert (COVERS / "dune.png").read_bytes() == b"not a picture"


def test_the_better_version_chooses_the_place_and_keeps_every_byte() -> None:
    for name in ("dune.png", "dune.png", "../settings.txt"):
        assert better.post("/covers", files=files(name, PICTURE)).status_code == 201
    saved = saved_files()
    assert len(saved) == 3
    assert {place.parent for place in saved} == {COVERS}
    assert all(place.read_bytes() == PICTURE for place in saved)


def test_wrong_and_large_files_leave_nothing_behind() -> None:
    wrong = better.post("/covers", files=files("dune.png", b"#!/bin/sh"))
    large = files("dune.png", PICTURE + b"x" * step3_better.LARGEST)
    assert wrong.status_code == 415
    assert better.post("/covers", files=large).status_code == 413
    assert saved_files() == []
