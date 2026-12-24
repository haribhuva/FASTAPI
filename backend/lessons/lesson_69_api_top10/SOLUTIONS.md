# Lesson 69: Solutions

## Easy

1. 4: too much.
2. 3: a field that is not theirs.
3. 9: a forgotten version.
4. 5: a route for librarians only.
5. 10: blind trust.

## Medium

`my_views.py`:

```python
from typing import Annotated

from fastapi import FastAPI, Header
from pydantic import BaseModel

app = FastAPI()

ASHA = {
    "id": 1,
    "name": "Asha",
    "email": "asha@example.com",
    "password_hash": "$argon2id$secret",
}


class PublicMember(BaseModel):
    id: int
    name: str


class MemberForLibrarians(PublicMember):
    email: str


@app.get("/members/1")
def show_member(
    x_role: Annotated[str, Header()] = "",
) -> MemberForLibrarians | PublicMember:
    view = MemberForLibrarians if x_role == "librarian" else PublicMember
    return view.model_validate(ASHA)
```

`test_my_views.py`:

```python
from fastapi.testclient import TestClient

from lessons.lesson_69_api_top10.my_views import app

client = TestClient(app)


def test_everybody_sees_little() -> None:
    assert client.get("/members/1").json() == {"id": 1, "name": "Asha"}


def test_librarians_see_a_little_more() -> None:
    answer = client.get("/members/1", headers={"X-Role": "librarian"})
    assert answer.json() == {"id": 1, "name": "Asha", "email": "asha@example.com"}
```

With `==`, the test also fails if somebody adds a field later. A test that looks only for `name` would stay green.

## Hard

`my_robot.py`:

```python
from fastapi import FastAPI


def extra_fields(app: FastAPI) -> list[str]:
    facts = app.openapi()
    models = facts.get("components", {}).get("schemas", {})
    found = []
    for path, methods in facts["paths"].items():
        for method, route in methods.items():
            content = route.get("requestBody", {}).get("content", {})
            if "application/json" not in content:
                continue
            schema = content["application/json"]["schema"]
            name = schema.get("$ref", "").split("/")[-1]
            model = models.get(name, schema)
            if model.get("additionalProperties") is not False:
                found.append(f"{method.upper()} {path}")
    return found
```

`test_my_robot.py`:

```python
from app.main import app as library
from lessons.lesson_69_api_top10 import step1_works, step3_better
from lessons.lesson_69_api_top10.my_robot import extra_fields


def test_the_robot_finds_the_loop_that_writes_everything() -> None:
    assert extra_fields(step1_works.app) == ["PATCH /me"]


def test_the_better_ones_refuse_unknown_fields() -> None:
    assert extra_fields(step3_better.app) == []
    assert extra_fields(library) == []
```

The robot sees only the outer model. A model **inside** another one can still accept too much.

## Quiz

1. The app writes all fields that a visitor sends into the object, also those that nobody planned.
2. If you forget something, it stays hidden. With a list of secrets, what you forget goes out.
3. It has the old holes, and nobody looks after it.
4. The partner can make mistakes, or can be attacked. Then the attack comes to us through them.
5. The list knows only what is common in all APIs. It does not know what is special in yours, such as 40 exam books.
