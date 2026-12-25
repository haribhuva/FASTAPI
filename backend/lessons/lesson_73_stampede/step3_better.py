"""Step 3: only one visitor asks. And a browser that has the page asks for less."""

import hashlib
from threading import Lock
from typing import Annotated

from fastapi import FastAPI, Header, Response
from fastapi.testclient import TestClient

from lessons.lesson_73_stampede.library import Database, Memory, crowd

only_one = Lock()


def best_books(memory: Memory, database: Database, seconds: float = 60) -> str:
    found = memory.get("best")
    if found is not None:
        return found
    with only_one:
        # While we waited for the lock, somebody else may have done the work.
        found = memory.get("best")
        if found is not None:
            return found
        answer = database.best_books()
        memory.set("best", answer, seconds)
        return answer


app = FastAPI()
PAGE = "Emma, Dune, Kim. " * 500


@app.get("/best")
def show_best(
    response: Response, if_none_match: Annotated[str | None, Header()] = None
) -> Response:
    """Send the page only if the visitor does not have it already."""
    tag = '"' + hashlib.sha256(PAGE.encode()).hexdigest()[:16] + '"'
    headers = {"ETag": tag, "Cache-Control": "public, max-age=60"}
    if if_none_match == tag:
        return Response(status_code=304, headers=headers)
    return Response(PAGE, media_type="text/plain", headers=headers)


if __name__ == "__main__":
    memory, database = Memory(), Database()
    waited = crowd(lambda: best_books(memory, database))
    print("50 visitors at the same moment. Questions:", database.asked)
    print(f"longest wait: {waited:.1f} s")

    client = TestClient(app)
    first = client.get("/best")
    print("first: ", first.status_code, len(first.content), "bytes")
    again = client.get("/best", headers={"If-None-Match": first.headers["etag"]})
    print("second:", again.status_code, len(again.content), "bytes")
