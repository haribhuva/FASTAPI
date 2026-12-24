"""Step 1: receive a file, and say what we got."""

from fastapi import FastAPI, UploadFile

app = FastAPI(title="Book covers")


@app.post("/covers")
def add_cover(cover: UploadFile) -> dict[str, str | int | None]:
    return {"name": cover.filename, "type": cover.content_type, "bytes": cover.size}
