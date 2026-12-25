# Lesson 91: Exercises

## Easy: exact or approximate?

1. 3,000 books in a school library.
2. 20 million product pictures, 500 questions each second.
3. 5 million letters, but each member searches only in their own 200.
4. "Is this text a copy of another one?" A mistake would be expensive.

## Medium: the recall by hand

The true nearest are `{1, 2, 3, 4}` and `{5, 6, 7, 8}`. Two searches found `{1, 2, 3, 9}` and `{5, 6, 7, 8}`. Calculate the recall by hand, and compare with `recall` from `library.py`. What does the number **not** say about the missing text?

## Hard: the best wheel

In `my_wheel.py`, write `cheapest(connection, questions, wanted: float) -> int`. It tries `ef_search` 10, 20, 40, 80, 160 and 320, and returns the first one whose recall is at least `wanted`. Raise a `LookupError` if none is good enough.

Test it with 20,000 texts and 0.95.

## Quiz

1. Why does a normal index not help?
2. What does a recall of 0.9 mean?
3. Why did the search for children's books find almost nothing?
4. What does `ef_search` change?
5. Why does our library have no such index?
