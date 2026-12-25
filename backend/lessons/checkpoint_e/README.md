# Checkpoint E: the most borrowed books

You have finished lessons 70 to 83. First answer the review quiz in the [roadmap](../../ROADMAP.md). Then build this feature yourself, in the real Smart Library.

There is no solution in this folder, on purpose. Try first. Then ask for a review of your work.

## The task

The start page should show the ten most borrowed books. Everybody opens it, and most of them see the same list.

| Request | What it does | Good answer |
|---|---|---|
| `GET /books/most-borrowed` | The ten books that were borrowed most often. With the same number, the lower `id` comes first | 200 and a list of `id`, `title`, `author` and `times_borrowed` |

The rules:

- No login is needed. The answer never shows **who** borrowed a book.
- Books that nobody has borrowed yet are not in the list.
- After a loan, the next request shows the new number.
- If Redis is gone, the page still works.

**Look out, there is a trap.** When a book comes back, its loan is deleted. So the table `loans` knows only who has a book **now**. What do you count then? You must decide:

1. Do you change what is saved (a new column or a new table, with a migration)?
2. Or do you change what the page promises ("borrowed at the moment")?

Both can be right. Write your decision, and one reason, as a comment above the route. If you take the second one, also think about what happens when a book comes back.

## First measure, then cache

The order is the exercise. Do not begin with the cache.

1. **Write the simple version**, without a cache. Test it.
2. **Fill a practice database.** `practice_database()` from `app/practice_database.py` gives you an empty one. Put in at least 10,000 books and 200,000 loans. Three books prove nothing.
3. **Measure.** 200 requests: p50, p95 and p99 (lesson 70). Look at the plan with `EXPLAIN ANALYZE` (lesson 41).
4. **Repair the question first**, if the plan shows something. An index is cheaper than a cache. Measure again.
5. **Now the cache**, with `AppCache`, as in `GET /books/best`. Measure again.
6. **Clear it** when a loan changes. After the commit, not before.

Write down your own numbers. If a step brings nothing, that is a result too:

| | p50 | p95 | p99 | Hit rate |
|---|---|---|---|---|
| Simple | | | | no cache |
| Better question | | | | no cache |
| With the cache, and nobody borrows | | | | |
| With the cache, and somebody borrows each second | | | | |

The last line is the honest one. In a busy library, somebody borrows all the time.

## Test at least

- the order, also with two equal numbers
- a book without loans is missing
- the answer is empty in an empty library
- after a loan, the number is new, **with** a real cache (see `app/test_cache.py`)
- a loan that fails (no copy left) does not change the number
- the repetition with the same `Idempotency-Key` does not count twice
- without Redis, the answer is right
- no name and no email of a member is in the answer

Then break your code: take away the line that clears the cache. One test must turn red. If all stay green, repair the test.

## Think before you write

Write one or two sentences for each, as a comment in your code:

1. `/books/most-borrowed` and `/books/{book_id}`: does the order of the two routes matter? (lesson 9)
2. How old may the list be? Would "at most one minute old" be enough, without any clearing? What would become simpler? (lesson 72)
3. A thousand visitors come at the moment when the cache was cleared. What happens? And with three copies of the app? (lessons 73 and 82)
4. If you save a number in the row of the book, every loan writes to this row. Does this make anything slower that was quick before? (lesson 39)
5. Could a job do the counting? What would be better, and what worse? (lesson 83)

## Where to look again

| For | Lesson |
|---|---|
| p50, p95, p99 | 70 |
| Finding the slow part | 71 |
| The cache, and when to clear it | 72 |
| The crowd, and `Cache-Control` | 73 |
| Without Redis | 75 |
| The hit rate in the metrics | 77 |
| Groups and counting in SQL | 26, 28 |
| A migration for a table that is in use | 43 |

## You are done when

- [ ] `uv run pytest app` passes, and `TEST_ON=postgres uv run pytest app` too
- [ ] your table has your own numbers, and you can explain each of them
- [ ] you have seen a test fail because the cache was not cleared
- [ ] if you changed a table: the migration works up and down, and `uv run alembic check` finds nothing to do
- [ ] the new route is in the list in `app/test_permissions.py`
- [ ] you can say in one sentence whether the cache is **worth it** here. "No" is allowed.
