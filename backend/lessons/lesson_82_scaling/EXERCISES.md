# Lesson 82: Exercises

## Easy: is it a problem with three copies?

1. A dictionary `LAST_SEARCHES` in the memory shows each visitor their last searches.
2. `BOOKS_PER_PAGE = 20`, a fixed number in the code.
3. Pictures of members are saved in the folder `uploads/` beside the app.
4. A thread in the app sends "please bring your book back" every morning at 8.
5. Compiled regular expressions, kept in a variable.

## Medium: how many copies?

In `my_scale.py`, write two functions:

1. `most_visits(copies: int, own_ms: float, alone_ms: float) -> float`: the most visits in a second. `own_ms` is the work in the copy, and `alone_ms` the work that only one visit at a time can do. One copy serves one visit at a time. The result is the smaller one of two limits: what all copies can do, and what the common part can do.
2. `useful_copies(own_ms: float, alone_ms: float) -> int`: from how many copies on does one more not help?

Compare your first function with the right column of the table in part 6. Why is the measured number for 4 and 6 copies lower?

## Hard: only one copy sends the letters

Each copy wakes up at 8. Only **one** of them may do the morning work.

In `my_turn.py`, write `my_turn(cache: Cache, day: str) -> bool`. It returns `True` for exactly one caller each day. Use `cache.client.set(name, 1, nx=True, ex=...)`. `nx` means: only if the name does not exist yet.

1. Test it with 8 threads. Use `practice_cache()`, and begin the name with `cache.prefix`.
2. What happens if the copy that got `True` dies before it has finished? Which other solution do you know?

## Quiz

1. What does "stateless" mean?
2. Why is a limit that is counted in memory a **silent** mistake?
3. Why does Redis run the bucket as a script?
4. When do more copies make it worse?
5. Name one advantage of up, and one of out.
