# Lesson 53: Exercises

## Easy: 401 or 403?

1. Somebody without a login wants to see their loans.
2. Asha, who is logged in, wants to delete a book.
3. Asha types a wrong password.

And: why do we not simply tell her "this email address is unknown"?

## Medium: say what is wrong with a new password

In `my_rules.py` in this folder, write `problem_with(password, email) -> str | None`. It returns a text for the first broken rule, or `None`:

1. at least 15 characters, and at most 128
2. not in a list of common passwords (make a small one, and ignore capital letters)
3. it does not contain the name from the email address, such as `asha`. Ignore this rule if the name has fewer than 4 letters
4. not only one letter again and again

Test each rule in `test_my_rules.py`.

```bash
uv run pytest lessons/lesson_53_passwords/test_my_rules.py
```

## Hard: old passwords must become safe

A library has kept its passwords as SHA-256 for years: `hashlib.sha256(password.encode()).hexdigest()`, as in step 2. You cannot calculate them back. Asha comes only once a year. How do you protect **her** hash today, without waiting for her?

Hint: you can hash a hash. In `my_rescue.py`, write:

- `wrap(old_hash: str) -> str`: makes a safe value out of an old one, without the password. Put a mark in front, such as `sha256+`, so that you recognize it later.
- `log_in(stored: dict[str, str], email, password) -> bool`: checks both kinds, and replaces a wrapped value by a normal one after a good login.

## Quiz

1. What is the difference between identity and permission?
2. What is salt good for?
3. Why must a password hash be slow?
4. Why do we hash passwords, and not encrypt them?
5. Why do we check a password even for an unknown member?
