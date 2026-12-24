"""Step 3: a size limit, a check of the content, and a name of our own."""

import shutil
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile

app = FastAPI(title="Careful uploads")

FOLDER = Path("practice/uploads/covers")
LARGEST = 2 * 1024 * 1024
# Every PNG picture begins with these eight bytes.
PNG_START = b"\x89PNG\r\n\x1a\n"


@app.post("/covers", status_code=201, max_body_size=LARGEST)
def add_cover(cover: UploadFile) -> dict[str, str]:
    """Save a PNG picture under a name that we choose."""
    if cover.file.read(len(PNG_START)) != PNG_START:
        raise HTTPException(status_code=415, detail="Please send a PNG picture")
    cover.file.seek(0)

    FOLDER.mkdir(parents=True, exist_ok=True)
    name = f"{uuid.uuid4().hex}.png"
    with (FOLDER / name).open("wb") as target:
        shutil.copyfileobj(cover.file, target)
    return {"saved": name}
