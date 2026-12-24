# Lesson 69: Exercises

## Easy: which line of the list?

Give the number from 1 to 10.

1. `GET /books?limit=100000000` is allowed.
2. `PATCH /reviews/3` with `{"member_id": 2}` makes Ben the writer.
3. `test.library.example` still runs, with the version from two years ago.
4. A normal member can call `DELETE /books/3`.
5. We save what the weather service sends, without looking.

## Medium: one door, two views

A librarian may see the email address of a member. Another member sees only the name.

In `my_views.py`, write an app with `GET /members/1`. The header `X-Role: librarian` (only for this exercise) gives `{"id", "name", "email"}`, and everybody else gets `{"id", "name"}`. Write two models. Decide **on the server** which one is used, and return the finished model. Use a dictionary with a member who also has a `password_hash`.

In the test, compare the **whole** answer with `==`, and not only one field. Why?

```bash
uv run pytest lessons/lesson_69_api_top10/test_my_views.py
```

## Hard: a curious robot

In `my_robot.py`, write `extra_fields(app) -> list[str]`. It finds each route that accepts unknown fields quietly.

For each route in `app.openapi()["paths"]` with a JSON body that is a model, look at the description of the model in `components`. A model with `extra="forbid"` has `"additionalProperties": false`. Return all others, such as `"PATCH /me"`. A body without a model (such as `dict`) is suspicious as well.

Test it with step 1, with step 3, and with the real app.

## Quiz

1. What is mass assignment?
2. Why is a list of allowed fields safer than a list of secret ones?
3. Why is an old version of an API dangerous?
4. Why must we check the answers of a partner whom we trust?
5. Why does a list like this one not replace a threat model?
