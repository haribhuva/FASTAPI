"""Step 1: a role for each person, and a dependency that asks for it."""

from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

from lessons.lesson_57_roles_scopes.library import new_roles

roles = new_roles()


def get_name(x_name: Annotated[str | None, Header()] = None) -> str:
    """Only for this step: a real app looks at the session (lesson 54)."""
    if x_name not in roles:
        raise HTTPException(401, "Please log in")
    return x_name


def get_librarian(name: Annotated[str, Depends(get_name)]) -> str:
    if roles[name] != "librarian":
        raise HTTPException(403, "Only librarians may do this")
    return name


app = FastAPI()


@app.delete("/books/{book_id}", status_code=204)
def remove_book(
    book_id: int, librarian: Annotated[str, Depends(get_librarian)]
) -> None:
    pass


if __name__ == "__main__":
    client = TestClient(app)
    for name in ("nobody", "asha", "libby"):
        answer = client.delete("/books/1", headers={"X-Name": name})
        print(f"{name:7} {answer.status_code}")
