# Lesson 100: Exercises

Test only your own app, on your own computer.

## Easy: what is wrong with this test?

1. "We sent 10,000 requests to `/health/live`. The app can serve 900 in each second."
2. "The average was 80 ms."
3. "20 testers sent requests, each one after the answer to the last one. At the end, the app was very slow, so only few requests were sent."
4. "It worked once with 200 visitors each second. So we promise 200."

## Medium: how many people is that?

In `my_people.py`, write

- `people(visits_each_second: float, seconds_between_clicks: float) -> int`, how many people can be there at the same time,
- `processes(people: int, seconds_between_clicks: float, one_process: float, reserve: float = 0.5) -> int`, how many processes you need, if you use only a part of each one (`reserve=0.5` means: half of it stays free).

How many processes do you need for 1,000 people who click every 10 seconds, if one process can do 60 visits each second?

## Hard: find the edge

`find_limit` in [step3_better.py](step3_better.py) tries 60, 80, 100 and 120, and stops at the first bad one. In `my_edge.py`, write

`find_edge(good: Callable[[float], bool], low: float, high: float, width: float) -> float`

It cuts the way into halves again and again, until the edge is known to within `width`. It returns the highest speed that was good. And because results near the edge jump, a speed counts as good only if it was good **three times** one after another.

Check first whether `low` is good at all. If not, return 0. If `high` is good, return `high`.

## For real

Run `app.load_test` against your own app, with 10, 20, 40 and 80 visits each second. Write a sentence like the one in the lesson, for your computer. What is on your computer the first thing that becomes slow?

## Quiz

1. Why do we write down the goal before the test?
2. Why did the app of yesterday stand still, although the processor had nothing to do?
3. Why does it help to let only 30 visitors in, if there are 40 threads?
4. Why is a quick `503` better than waiting for a long time?
5. Why did the tester itself get a line in the table?
