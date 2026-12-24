# Lesson 58: Solutions

## Easy

1. May you use this route? Only librarians should.
2. Who are you?
3. Is this yours?
4. Is this yours? The owner must come from the session.

## Medium

`my_extend.py`:

```python
from fastapi import FastAPI, HTTPException

from lessons.lesson_58_objects.library import Loan, filled
from lessons.lesson_58_objects.step3_better import visible_loans
from lessons.lesson_58_objects.web import Db, Me

app = FastAPI()
app.state.engine = filled()


@app.put("/loans/{loan_id}/title")
def change_title(loan_id: int, title: str, me: Me, db: Db) -> str:
    loan = db.scalars(visible_loans(me).where(Loan.id == loan_id)).one_or_none()
    if loan is None:
        raise HTTPException(404, "Loan not found")
    loan.title = title
    db.commit()
    return title
```

`test_my_extend.py`:

```python
import pytest
from fastapi.testclient import TestClient

from lessons.lesson_58_objects.my_extend import app


@pytest.mark.parametrize(("member", "status"), [("1", 404), ("2", 200), ("3", 200)])
def test_who_may_change_bens_loan(member: str, status: int) -> None:
    answer = TestClient(app).put(
        "/loans/2/title", params={"title": "Emma"}, headers={"X-Member": member}
    )
    assert answer.status_code == status
```

## Hard

`my_attacker.py`:

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient


def foreign_answers(app: FastAPI, member_id: int, loan_id: int) -> dict[str, int]:
    client = TestClient(app)
    answers = {}
    for path, methods in app.openapi()["paths"].items():
        if "{loan_id}" not in path:
            continue
        for method in methods:
            answer = client.request(
                method,
                path.replace("{loan_id}", str(loan_id)),
                headers={"X-Member": str(member_id)},
            )
            answers[f"{method.upper()} {path}"] = answer.status_code
    return answers
```

`test_my_attacker.py`:

```python
from lessons.lesson_58_objects import step1_works, step3_better
from lessons.lesson_58_objects.my_attacker import foreign_answers


def test_no_route_opens_a_foreign_loan() -> None:
    answers = foreign_answers(step3_better.app, member_id=1, loan_id=2)
    assert len(answers) == 2
    assert set(answers.values()) == {404}


def test_the_attacker_finds_the_old_mistake() -> None:
    answers = foreign_answers(step1_works.app, member_id=1, loan_id=2)
    assert answers == {"GET /loans/{loan_id}": 200}
```

It does not find: lists that show too much, routes that need a body or a query parameter (they answer 422 before the check), and owners that are written into the body.

## Quiz

1. It sees only a path. It does not know whose loan it is.
2. So that nobody learns whether the loan exists.
3. Such addresses get around: in logs, in mails, in the history. Then everybody who has one gets in.
4. From the session.
5. For the owner, everything works. The mistake is only visible for a second person.
