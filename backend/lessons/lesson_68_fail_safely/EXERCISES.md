# Lesson 68: Exercises

## Easy: stop or continue?

The step in bold fails. What do we do?

1. **The check whether the session is still valid** cannot reach the database.
2. **The picture of a book** cannot be loaded.
3. A loan was written, but **subtracting the copy** fails.
4. **The limit for wrong logins** cannot be asked, because Redis is out of order.

## Medium: a memory for the door

Libby is angry: whenever the service is away for a minute, she cannot work.

In `my_memory.py`, write a class `Door` around a `DoorService`. `may_enter(name, now) -> bool` asks the service, and remembers a **yes** for 300 seconds. If the service fails, and there is a yes that is not too old, the answer is yes. In all other cases: no.

Test: Libby during a failure, Libby after 301 seconds, and Eve during a failure.

```bash
uv run pytest lessons/lesson_68_fail_safely/test_my_memory.py
```

What does this comfort cost? Think of a librarian who was dismissed today.

## Hard: find the friendly mistakes

In `my_search.py`, write `find_silent(folder: Path) -> list[str]`. It looks at all `.py` files, and finds each `except` that catches **everything** and says nothing. That is:

- there is no type after `except`, or the type is `Exception` or `BaseException`
- **and** nowhere inside is a `raise` or a call of something with a name such as `logger.warning`, `logger.error`, or `logger.exception`

Return texts such as `"desk.py:12"`. Hint: Python can read its own code. `ast.parse(text)` makes a tree of it, `ast.walk(tree)` goes through all parts, and an `ast.ExceptHandler` has `.type`, `.body` and `.lineno`. `ast.unparse(part)` makes text again.

Try it with this lesson, and with `app/`.

## Quiz

1. What does "fail closed" mean?
2. Why did Asha pay twice?
3. Why do we print the receipt after the commit, and not before?
4. Why is `except Exception` around a check for a permission dangerous?
5. Why can an attacker be interested in a failure?
