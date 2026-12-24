"""Step 2: DO NOT USE IN PRODUCTION. This upload trusts the visitor completely."""

from pathlib import Path

from fastapi import FastAPI, UploadFile

app = FastAPI(title="Trusting uploads")

# practice/ is ignored by Git.
FOLDER = Path("practice/uploads/covers")


@app.post("/covers", status_code=201)
def add_cover(cover: UploadFile) -> dict[str, str]:
    FOLDER.mkdir(parents=True, exist_ok=True)
    # The mistake: the whole file goes into memory at once, however big it is.
    content = cover.file.read()
    # The mistake: the visitor chooses the place where we write.
    place = FOLDER / cover.filename
    place.write_bytes(content)
    return {"saved": str(place)}
