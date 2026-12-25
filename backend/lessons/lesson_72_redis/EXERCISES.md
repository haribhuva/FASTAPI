# Lesson 72: Exercises

## Easy: to cache or not to cache?

Decide for each one, and give a reason:

1. The number of free copies of a book, shown before somebody borrows it.
2. The opening hours of the library.
3. `GET /me`: who is logged in?
4. How many books were lent last year.
5. One book, found by its number.

## Medium: the number of reviews

In `my_count.py`, write a function `count_reviews(cache, engine, book_id: int) -> int`. It says how many reviews a book has. The answer is remembered for 30 seconds. Use `cache.get_or_make`, with `TypeAdapter(int)`.

Write a test in `test_my_count.py` that asks for **two different** books. (Take the fixtures `cache` and `engine` from `test_lesson.py`.) What happens if you forget the number of the book in the key? Try it.

```bash
uv run pytest lessons/lesson_72_redis/test_my_count.py
```

## Hard: the small gap

Show the gap from section 7, without luck and without threads. `make` is your own function. So in the middle of it, you can play the second visitor:

1. The first visitor finds nothing, and asks the database.
2. **Now**, inside `make`, somebody else calls `review_badly`.
3. The first visitor saves the old answer.

Write this as `test_my_gap.py`. It should show that the cache is wrong now. Then answer: how long does the mistake last? Would it help to delete the key a second time, one second later?

## Quiz

1. What is a hit, and what is a miss?
2. Why does every key need an end, even if we delete it after each change?
3. Why do we first commit, and then forget?
4. Asha sees the loans of Ben. What was wrong with the key?
5. Redis stops. What should the visitors notice?
