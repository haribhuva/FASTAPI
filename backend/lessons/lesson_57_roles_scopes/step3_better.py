"""Step 3: a token gets at most what the role allows, and the role is asked again."""

from fastapi.testclient import TestClient

from lessons.lesson_57_roles_scopes.app_with_scopes import make_app
from lessons.lesson_57_roles_scopes.library import MAY
from lessons.lesson_57_roles_scopes.step2_breaks import log_in


def grant(role: str, wanted: list[str]) -> list[str]:
    return sorted(set(wanted) & MAY[role])


def still_allowed(role: str, scopes: set[str]) -> set[str]:
    """What the token says, and what the role allows today. Both must agree."""
    return scopes & MAY[role]


if __name__ == "__main__":
    client = TestClient(make_app(grant, still_allowed))
    asha = log_in(client, "asha", "books:write")
    print("Asha, books:write:  ", client.delete("/books/1", headers=asha).status_code)
    print("Asha, own page:     ", client.get("/me", headers=asha).status_code)
    report = log_in(client, "libby", "loans:read")
    print("report, all loans:  ", client.get("/loans", headers=report).status_code)
    print("report, delete book:", client.delete("/books/1", headers=report).status_code)
    libby = log_in(client, "libby", "books:write")
    client.app.state.roles["libby"] = "member"
    print("Libby has left:     ", client.delete("/books/1", headers=libby).status_code)
