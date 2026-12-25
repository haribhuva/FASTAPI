# Lesson 77: Exercises

## Easy: is this a good label?

1. `status`, such as 200 or 404
2. `member_id`
3. `route`, such as `/books/{book_id}`
4. `search_word`
5. `result`, with the values `hit` and `miss`

## Medium: is the goal reached?

"95 of 100 visits take at most 0.05 seconds." In `my_goal.py`, write a function `share_within(registry, border: float) -> float`. It returns the part of all visits that took at most `border` seconds, such as 0.98.

Use the histogram from `step3_better.py`. If there is no class with this border, raise a `ValueError`. Why can you not simply answer for 0.07?

## Hard: add up two copies

In `my_sum.py`, write `add_up(registries: list[CollectorRegistry]) -> dict[float, float]`. It adds up the classes of several copies of the app. The result has the border as key, and the number of visits as value.

Then calculate the p98 of both copies together, and compare it with the average of the two single p98. Take the visits from `an_hour()`: give the first copy all the visits below one second, and the second copy only the slow ones.

## Quiz

1. Which question does a metric answer, which one a trace, and which one a log?
2. Why does a histogram not need more memory with more visits?
3. Why is the path a bad label?
4. Why can you add up histograms of several copies, but not their p99?
5. Why should the bell be outside of the app?
