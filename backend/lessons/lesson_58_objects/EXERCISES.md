# Lesson 58: Exercises

## Easy: which question is missing?

Who are you, may you use this route, or is this yours?

1. `DELETE /books/3` works for every member.
2. `GET /loans/7` works without a login.
3. `PUT /loans/7/extend` works for every member, for every loan.
4. `POST /reviews` with `{"member_id": 2}` works for Asha, whose number is 1.

## Medium: extend a loan

In `my_extend.py` in this folder, add a route `PUT /loans/{loan_id}/title` to an app of your own. (In our small table, the title is the only thing that can be changed.) It gets the new title as a query parameter.

Members change only their own loans, and librarians all. Use `visible_loans`, `Me` and `Db`. Do not forget `app.state.engine = filled()`.

In `test_my_extend.py`, write the **attacker's test first**, and see it fail with a version that has no rule.

```bash
uv run pytest lessons/lesson_58_objects/test_my_extend.py
```

## Hard: an attacker for every route

Tests are often forgotten for new routes. In `my_attacker.py`, write `foreign_answers(app, member_id, loan_id) -> dict[str, int]`. It looks at all routes in `app.openapi()["paths"]` whose path contains `{loan_id}`. It calls each one as this member, with this loan of **somebody else**, and returns the status for each, such as `{"GET /loans/{loan_id}": 404}`.

Then test: for `step3_better.app`, all of them are 404. For `step1_works.app`, one is not.

What could your attacker not find?

## Quiz

1. Why can a middleware not answer the question "is this yours"?
2. Why do we answer 404 for the loan of somebody else?
3. Why do random numbers in the address not replace the check?
4. Where must the owner of a new review come from?
5. Why did a test with only one member not find the mistake?
