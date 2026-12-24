# Lesson 57: Solutions

## Easy

1. Only read loans.
2. Only write books. The role does not allow `members:delete`.
3. Nothing that needs a scope.
4. Nothing. The role of today counts.

## Medium

`my_roles.py`:

```python
MAY = {
    "member": set(),
    "helper": {"loans:read"},
    "librarian": {"books:write", "loans:read"},
}


def grant(role: str, wanted: list[str]) -> list[str]:
    return sorted(set(wanted) & MAY.get(role, set()))


def still_allowed(role: str, scopes: set[str]) -> set[str]:
    return scopes & MAY.get(role, set())
```

`test_my_roles.py`:

```python
import pytest
from fastapi.testclient import TestClient

from lessons.lesson_57_roles_scopes.app_with_scopes import make_app
from lessons.lesson_57_roles_scopes.my_roles import grant, still_allowed
from lessons.lesson_57_roles_scopes.step2_breaks import log_in


@pytest.mark.parametrize(
    ("role", "loans", "delete"),
    [
        ("member", 403, 403),
        ("helper", 200, 403),
        ("librarian", 200, 204),
        ("ghost", 403, 403),
    ],
)
def test_each_role(role: str, loans: int, delete: int) -> None:
    client = TestClient(make_app(grant, still_allowed))
    client.app.state.roles["asha"] = role
    asha = log_in(client, "asha", "loans:read books:write")
    assert client.get("/loans", headers=asha).status_code == loans
    assert client.delete("/books/1", headers=asha).status_code == delete
```

`MAY.get(role, set())` gives an unknown role nothing. If in doubt, the answer is no.

## Hard

`my_doors.py`:

```python
from fastapi import FastAPI


def open_doors(app: FastAPI) -> set[tuple[str, str]]:
    return {
        (method.upper(), path)
        for path, methods in app.openapi()["paths"].items()
        for method, facts in methods.items()
        if not facts.get("security")
    }
```

`test_my_doors.py`:

```python
from lessons.lesson_57_roles_scopes.app_with_scopes import make_app
from lessons.lesson_57_roles_scopes.my_doors import open_doors
from lessons.lesson_57_roles_scopes.step3_better import grant, still_allowed


def test_only_the_login_is_open() -> None:
    assert open_doors(make_app(grant, still_allowed)) == {("POST", "/token")}


def test_a_forgotten_rule_is_found() -> None:
    app = make_app(grant, still_allowed)

    @app.delete("/members")
    def forgotten() -> None:
        pass

    assert ("DELETE", "/members") in open_doors(app)
```

One hole is left: a route with `include_in_schema=False` is not in this list, so nobody checks it.

Our real app reads the cookie with a normal `Cookie` parameter. So FastAPI does not know that this is security, and writes no `"security"`. `app/test_permissions.py` has a list written by hand, and it **tries** each route without a login. That is stronger: it tests what happens, and not what the documentation says.

## Quiz

1. A role belongs to a person, a scope to a token.
2. FastAPI collects them, and shows them in `/docs`. You must compare them.
3. The person may have lost the role since the token was made.
4. Everybody can send the request without the button.
5. Only the school.
