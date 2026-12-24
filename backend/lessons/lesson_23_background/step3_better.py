"""Step 3: a small job queue in files. If a program crashes, no letter is lost."""

import json
import time
import uuid
from collections.abc import Callable
from pathlib import Path

LARGEST_NUMBER_OF_TRIES = 3


class JobQueue:
    """Each job is one small file. The folder's name tells its state."""

    def __init__(self, folder: Path) -> None:
        self.waiting = folder / "waiting"
        self.working = folder / "working"
        self.failed = folder / "failed"
        for place in (self.waiting, self.working, self.failed):
            place.mkdir(parents=True, exist_ok=True)

    def add(self, name: str) -> str:
        """Write the job down. Only then may we promise it."""
        job_id = uuid.uuid4().hex
        self._save({"id": job_id, "name": name, "tries": 0})
        return job_id

    def _save(self, job: dict) -> None:
        # Write under another name first, so nobody reads half a job.
        draft = self.working / f"{job['id']}.draft"
        draft.write_text(json.dumps(job))
        draft.rename(self.waiting / f"{job['id']}.json")

    def bring_back_unfinished(self) -> None:
        """After a crash, jobs that somebody had started must wait again."""
        for place in self.working.glob("*.json"):
            place.rename(self.waiting / place.name)

    def work_once(self, do_job: Callable[[dict], None]) -> bool:
        """Do one waiting job. Return False if there was none."""
        for place in sorted(self.waiting.glob("*.json")):
            mine = place.rename(self.working / place.name)
            try:
                job = json.loads(mine.read_text())
            except json.JSONDecodeError:
                # A damaged note must not stop the others. A person can look at it.
                mine.rename(self.failed / mine.name)
                return True
            try:
                do_job(job)
            except Exception as error:
                job["tries"] += 1
                job["error"] = repr(error)
                if job["tries"] < LARGEST_NUMBER_OF_TRIES:
                    self._save(job)
                else:
                    (self.failed / place.name).write_text(json.dumps(job))
            mine.unlink()
            return True
        return False


def send_letter(job: dict) -> None:
    """Pretend to send a letter. Ravi's mail service is broken."""
    if job["name"] == "Ravi":
        raise ConnectionError("the mail service does not answer")
    print(f"letter sent to {job['name']}")


if __name__ == "__main__":
    # The worker: a second program, beside the web app.
    queue = JobQueue(Path("practice/letters"))
    queue.bring_back_unfinished()
    print("The worker is waiting for letters. Ctrl+C stops it.")
    while True:
        if not queue.work_once(send_letter):
            time.sleep(1)
