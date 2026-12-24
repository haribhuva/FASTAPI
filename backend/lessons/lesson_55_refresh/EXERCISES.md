# Lesson 55: Exercises

## Easy: what must end?

Which logins must end, all of them, one, or none?

1. Ben clicks on "log out" on his laptop.
2. Ben changes his password.
3. Ben changes his name.
4. A ticket is used for the second time.

## Medium: my devices

In `my_devices.py` in this folder, write:

- `devices(session, member_id) -> int`: how many logins (families) this member has now. Used-up tickets of the same family count only once.
- `log_out_everywhere(session, member_id) -> None`

`func.count(RefreshToken.family.distinct())` counts each family once. Test with two members, and make sure that Ben stays logged in when Asha leaves everywhere.

```bash
uv run pytest lessons/lesson_55_refresh/test_my_devices.py
```

## Hard: the same ticket twice, at the same moment

Prove that one ticket never gives two new tickets, even when all come at once. In `test_my_race.py`, use the fixture `postgres`, make the tables with `Base.metadata.create_all(postgres)`, and send the same ticket eight times at once, each with its own `Session`. Remember lesson 39: call `session.connection()` before `Barrier.wait()`.

1. How many get a new ticket?
2. Does this new ticket still work afterwards? Why? Is that good?

## Quiz

1. Why does an access token live only for minutes?
2. Why is the refresh token in a list, and the access token not?
3. What does "rotation" mean?
4. Why must the honest user log in again too, after a theft?
5. What must happen when the password is changed?
