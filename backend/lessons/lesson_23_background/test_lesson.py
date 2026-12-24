"""Proves the claims made in lesson 23."""

import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from lessons.lesson_23_background import step1_works, step3_better
from lessons.lesson_23_background.step3_better import JobQueue


def names(folder: Path) -> list[str]:
    return [place.name for place in folder.iterdir()]


def test_a_background_task_runs_after_the_answer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sent = []
    monkeypatch.setattr(step1_works, "send_letter", sent.append)
    response = TestClient(step1_works.app).post("/quick/Asha")
    assert response.json() == {"message": "Welcome, Asha"}
    assert sent == ["Asha"]  # the test client waits for the background task


def test_a_crash_loses_promised_letters() -> None:
    result = subprocess.run(
        [sys.executable, str(Path(step1_works.__file__).with_name("step2_breaks.py"))],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.stdout.count("A letter is on its way") == 3
    assert "letter sent to Asha" in result.stdout
    assert "letter sent to Ravi" not in result.stdout
    assert "letter sent to Mina" not in result.stdout


def test_a_job_is_done_once_and_then_gone(tmp_path: Path) -> None:
    queue = JobQueue(tmp_path)
    queue.add("Asha")
    done = []
    assert queue.work_once(done.append) is True
    assert queue.work_once(done.append) is False
    assert [job["name"] for job in done] == ["Asha"]


def test_a_job_survives_a_crash_in_the_middle(tmp_path: Path) -> None:
    queue = JobQueue(tmp_path)
    queue.add("Mina")

    def crash(job: dict) -> None:
        raise KeyboardInterrupt  # not caught by "except Exception", like a kill

    with pytest.raises(KeyboardInterrupt):
        queue.work_once(crash)

    new_worker = JobQueue(tmp_path)
    new_worker.bring_back_unfinished()
    done = []
    assert new_worker.work_once(done.append) is True
    assert done[0]["name"] == "Mina"


def test_a_damaged_note_does_not_stop_the_others(tmp_path: Path) -> None:
    queue = JobQueue(tmp_path)
    (queue.waiting / "0.json").write_text("")
    queue.add("Asha")
    done = []
    while queue.work_once(done.append):
        pass
    assert [job["name"] for job in done] == ["Asha"]
    assert names(queue.failed) == ["0.json"]


def test_a_job_that_always_fails_is_kept_for_a_person(tmp_path: Path) -> None:
    queue = JobQueue(tmp_path)
    job_id = queue.add("Ravi")
    while queue.work_once(step3_better.send_letter):
        pass
    assert names(queue.failed) == [f"{job_id}.json"]
    assert '"tries": 3' in (queue.failed / f"{job_id}.json").read_text()
    assert names(queue.waiting) == names(queue.working) == []
