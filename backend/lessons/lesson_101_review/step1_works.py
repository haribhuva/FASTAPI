"""A review with a list: is everything there that should be there?"""

from fastapi.testclient import TestClient

from lessons.lesson_101_review.library import PASSWORD, practice_app


def go_through_the_list(visitor: TestClient) -> dict[str, bool]:
    asha = {"name": "Asha", "email": "asha@example.com", "password": PASSWORD}
    first = visitor.get("/books")
    book = {"title": "Kim", "author": "Rudyard Kipling", "pages": 368}
    strange = visitor.get("/books", headers={"Host": "evil.example"})
    foreign = {"Origin": "https://evil.example"}
    return {
        "short passwords are refused": visitor.post(
            "/members", json=asha | {"password": "Dune2026!"}
        ).status_code
        == 422,
        "changes need a login": visitor.post("/books", json=book).status_code == 401,
        "foreign pages are refused": visitor.post(
            "/logout", headers=foreign
        ).status_code
        == 403,
        "foreign host names are refused": strange.status_code == 400,
        "careful headers are there": "x-content-type-options" in first.headers,
        "no secret in the answer": "password"
        not in visitor.post("/members", json=asha).text,
    }


def main() -> None:
    with practice_app() as visitor:
        for name, good in go_through_the_list(visitor).items():
            print("good " if good else "WRONG", name)


if __name__ == "__main__":
    main()
