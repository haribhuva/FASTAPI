# Lesson 93: Exercises

## Easy: words or meaning?

1. "ISBN 978-0441013593"
2. "Something calm for the evening"
3. "Sherlock Holmes"
4. "A book like the one about the boy and the wolves"

## Medium: RRF by hand

List one: `a, b, c`. List two: `c, a, d`. Calculate the points for all four (with 60), and the order. Check it with `join_lists`.

## Hard: one voice counts more

In `my_weights.py`, write `join_weighted(lists: list[tuple[list[str], float]]) -> list[str]`. Each list has a weight. With weight 0, a list does not count at all.

Then find a rule for the weight: if the question holds a digit, or a word that begins with a capital letter and is not the first word, the search by words should count more. Write `weights(question: str) -> tuple[float, float]`, first for words and then for meaning. Return `(3.0, 1.0)` in this case, and otherwise `(1.0, 1.0)`. When does this rule fail?

## Quiz

1. Why does the search by meaning miss many names?
2. Why can we not simply add the two scores?
3. What does a reranker do?
4. Why did the first place become worse for descriptions?
5. How many questions do you need to believe a difference of 5%?
