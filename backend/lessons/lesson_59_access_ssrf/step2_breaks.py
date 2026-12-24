"""Step 2: DO NOT USE IN PRODUCTION. A forgotten check, and an obedient messenger."""

from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from lessons.lesson_59_access_ssrf.library import get_librarian, get_name, inner_server
from lessons.lesson_59_access_ssrf.step1_works import fetch

app = FastAPI()


@app.get("/members")
def list_members(librarian: Annotated[str, Depends(get_librarian)]) -> list[str]:
    return ["asha", "ben"]


@app.get("/members/export")
def export_members() -> str:  # The mistake: nobody asks who is there.
    return "asha@example.com, ben@example.com"


@app.post("/covers")
def add_cover(address: str, name: Annotated[str, Depends(get_name)]) -> str:
    return fetch(address).decode(errors="replace")  # The mistake: any address.


if __name__ == "__main__":
    client = TestClient(app)
    print("export without a login:", client.get("/members/export").text)
    with inner_server() as address:
        answer = client.post(
            "/covers", params={"address": address}, headers={"X-Name": "asha"}
        )
        print("a 'picture' for Asha: ", answer.text)
