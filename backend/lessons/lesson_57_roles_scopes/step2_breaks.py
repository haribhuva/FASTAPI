"""Step 2: DO NOT USE IN PRODUCTION. Everybody gets the scopes that they ask for."""

from fastapi.testclient import TestClient

from lessons.lesson_57_roles_scopes.app_with_scopes import make_app


def grant_everything(role: str, wanted: list[str]) -> list[str]:
    return wanted


def believe_the_token(role: str, scopes: set[str]) -> set[str]:
    return scopes


def log_in(client: TestClient, name: str, scope: str = "") -> dict[str, str]:
    """Return the header with the token."""
    form = {"username": name, "password": f"password of {name}", "scope": scope}
    token = client.post("/token", data=form).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


if __name__ == "__main__":
    client = TestClient(make_app(grant_everything, believe_the_token))
    asha = log_in(client, "asha", "books:write")
    print("Asha asked nicely:", client.delete("/books/1", headers=asha).status_code)
    libby = log_in(client, "libby", "books:write")
    client.app.state.roles["libby"] = "member"
    print("Libby has left:   ", client.delete("/books/1", headers=libby).status_code)
