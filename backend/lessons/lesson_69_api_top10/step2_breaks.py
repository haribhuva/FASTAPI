"""Step 2: DO NOT USE IN PRODUCTION. Three risks that we have not met yet."""

from fastapi.testclient import TestClient

from lessons.lesson_69_api_top10.step1_works import app

if __name__ == "__main__":
    client = TestClient(app)
    print("too much in the answer:", client.get("/me").json())
    changed = client.patch("/me", json={"is_librarian": True}).json()
    print("Asha is a librarian now:", changed["is_librarian"])
    print(
        "a forgotten route, no login:", len(client.get("/v0/members").json()), "member"
    )
    book = client.put("/books/666").json()
    print(
        "from the other service:",
        book["pages"],
        "pages,",
        len(book["title"]),
        "letters",
    )
