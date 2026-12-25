# Lesson 90: Exercises

## Easy: letters or meaning?

1. "Do you have ISBN 978-0441013593?"
2. "Something funny for my grandmother."
3. "Books by Jane Austen."
4. "A story in which somebody is all alone."

## Medium: books like this one

In `my_similar.py`, write `like_this(db: Session, title: str, most: int = 2) -> list[str]`. It gives back the titles of the books that are most similar to a given one, using the table `Text` from `library.py`. The book itself must not be in the list.

You need no embedder for this. Why?

## Hard: find the border

In `my_border.py`, write `best_border(inside: list[float], outside: list[float]) -> tuple[float, int]`. `inside` holds the similarities of right books, `outside` those of questions that no book answers. Find the border with the fewest mistakes, and return it with the number of mistakes. A value that is equal to the border counts as found. Often many borders are equally good. So try only the middle between two neighbouring values, and also 0 and 1. If several are equally good, take the lowest.

Try it with `inside=[0.58, 0.64, 0.7, 0.45]` and `outside=[0.41, 0.48, 0.44]`. Which kind of mistake would you rather have: a right book that is missing, or a question without a right book that gets one anyway?

## Quiz

1. What does a cosine distance of 0 mean?
2. Why does "the three nearest" need a border?
3. What happens if you mix numbers of two embedders?
4. Why does a job make the embeddings, and not the request?
5. How does the time grow if you have ten times as many texts?
