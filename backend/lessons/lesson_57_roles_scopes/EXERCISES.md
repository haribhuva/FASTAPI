# Lesson 57: Exercises

## Easy: who may do it?

The role allows `{"books:write", "loans:read"}`. What may a token do that has these scopes?

1. `loans:read`
2. `books:write members:delete`
3. none
4. The token has `books:write`, but since this morning, the person is only a normal member.

## Medium: a helper

A new role `helper` may read all loans, but not change books. In `my_roles.py` in this folder, make your own `MAY` with three roles, and your own `grant` and `still_allowed`. Do not change the files of the lesson.

An unknown role must not lead to an error 500, and it must not be allowed anything.

In `test_my_roles.py`, make Asha a helper with `client.app.state.roles["asha"] = "helper"`.

```bash
uv run pytest lessons/lesson_57_roles_scopes/test_my_roles.py
```

## Hard: find the forgotten door

In `my_doors.py`, write `open_doors(app: FastAPI) -> set[tuple[str, str]]`. It returns the method and the path of each route that has **no** security rule in `app.openapi()["paths"]`. Routes with `Security` or `OAuth2PasswordBearer` have an entry `"security"` there.

Test it with `make_app(grant, still_allowed)`: only `/token` may be open. Then add a route without a rule, and see that it is found. (`app.openapi()` remembers its answer. So add the route before the first call.)

Why does this not work for the real Smart Library, with its cookie? What does `app/test_permissions.py` do instead?

## Quiz

1. What is the difference between a role and a scope?
2. What does FastAPI do with the scopes, and what must you do?
3. Why do we ask for the role again, although the token has scopes?
4. Why is it not enough to hide the button "Delete"?
5. With "log in with your school account", who sees the password?
