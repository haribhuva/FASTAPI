"""Step 3, the web app. It only writes jobs down. The worker does them."""

from pathlib import Path

from fastapi import FastAPI

from lessons.lesson_23_background.step3_better import JobQueue

app = FastAPI(title="Safe letters")
queue = JobQueue(Path("practice/letters"))


@app.post("/members/{name}", status_code=202)
def join(name: str) -> dict[str, str]:
    job_id = queue.add(name)
    return {"message": f"Welcome, {name}. A letter will follow", "job": job_id}
