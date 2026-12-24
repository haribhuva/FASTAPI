# Lesson 62: Exercises

## Easy: which tool?

A slow hash (Argon2), encryption (Fernet), HTTPS, or "do not keep it at all"?

1. The passwords of members.
2. The telephone number that a librarian must read when a book is late.
3. The date of birth. Nobody knows why the form asks for it.
4. The login cookie on its way through the Wi-Fi of a café.

## Medium: a secret that belongs to one member

Somebody can change the database, but does not know the key. They copy Ben's **hidden** telephone number into Asha's row. The app can open it, and shows it to Asha.

In `my_owner.py`, write `protect_for(member_id, text) -> str` and `reveal_for(member_id, hidden) -> str`. If the hidden text belongs to another member, raise `WrongOwnerError`. Use `protect` and `reveal` from step 3, and put the owner **inside** the hidden text.

```bash
uv run pytest lessons/lesson_62_crypto/test_my_owner.py
```

## Hard: change the key of a whole table

In `my_rotation.py`, make a table `phones` with `id` and `hidden`. Write `change_all_keys(session, batch=100) -> int`. It locks every row again with the newest key, with one commit for each batch, and returns the number of rows.

Test: put 250 rows with the **old** key into an SQLite database in memory. After the change, a box that knows **only the new** key can read all of them.

Think: why may you throw the old key away only at the very end? What happens if the program stops in the middle?

## Quiz

1. What is the difference between a hash and encryption?
2. Why can everybody read Base64?
3. What does Fernet do if the content of the hidden text was changed?
4. Why is `random` wrong for codes and tokens?
5. The database and the key are on the same stolen disk. Does encryption help?
