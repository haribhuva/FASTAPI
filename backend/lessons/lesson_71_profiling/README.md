# Lesson 71: Profiling and load testing

After this lesson you can find the part of your code that really makes it slow, and prove that your repair helped.

## 1. The problem

The report of the library is slow. Three people look at the code, and each one knows the reason:

- "It is the counting. There is a loop!"
- "It is the JSON. Look at all those spaces!"
- "Python is just slow. We need another language."

Somebody works for two days, and repairs the counting. The report is exactly as slow as before.

People are bad at guessing where time is lost. That is not a shame. It only means: **measure first.**

## 2. First principles

Two kinds of tools answer two different questions.

- A **profiler** looks **into** the program: which function needs how much time?
- A **load test** looks from **outside**: how many visitors can it serve, and how long do they wait?

You need both. The profiler says **where** to repair. The load test says whether it **helped** the visitors.

One part of the program sets the speed of the whole. We call it the **bottleneck**, like the narrow neck of a bottle. If you make the rest of the bottle wider, the water does not flow faster.

There is a small calculation behind this. A part needs 10 of 100 milliseconds. You make it endlessly fast. The whole needs 90 now: only a tenth is gone. This rule is called **Amdahl's law**: a repair can never save more than what the part needed before.

**In the library:** you walk behind a clerk with a stopwatch, and write down each step. This is the profiler. The load test counts at the door how many people go in and come out.

**Where this picture stops being accurate:** a clerk with a stopwatch behind them works a little differently. So does a program. The profiler itself needs time, and functions that are called very often look slower than they are.

## 3. Make it work

The report in [step1_works.py](step1_works.py) reads 6,000 loans. It has three parts:

```python
def report(loans: Loans = LOANS) -> str:
    return make_text(count_titles(loans), find_readers(loans))
```

`count_titles` counts how often each book was lent. `find_readers` lists each member once. `make_text` makes the JSON.

```bash
uv run python -m lessons.lesson_71_profiling.step1_works
```

The answer is right. **Before you read on:** open the file and guess. Which of the three is the slow one?

## 4. Make it break

[step2_breaks.py](step2_breaks.py) is a repair without measuring. The counting now uses `Counter`, a tool of Python that is made for it. And the JSON has no spaces any more. Both are sensible ideas.

```bash
uv run python -m lessons.lesson_71_profiling.step2_breaks
```

```text
letters: 21004
```

Before, there were 31,519 letters. So the text is a third shorter. That looks like success. Now a load test, with four visitors at once. (The numbers come from `measure.py`. You run it in section 6.)

| | Served each second | p50 |
|---|---|---|
| Before | 35 | 73.6 ms |
| After the guessed repair | 33 | 77.9 ms |

Nothing. The work was for nothing, and nobody would have noticed without a measurement.

## 5. Make it right

`cProfile` is a profiler that comes with Python. From [step3_better.py](step3_better.py):

```python
profile = cProfile.Profile()
profile.enable()
for _ in range(20):
    step1_works.report()
profile.disable()
pstats.Stats(profile).strip_dirs().sort_stats("tottime").print_stats(5)
```

We make the report twenty times, so that chance matters less. `pstats` sorts the result, and prints the first five lines.

```bash
uv run python -m lessons.lesson_71_profiling.step3_better
```

```text
         126241 function calls in 0.695 seconds
...
   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
       20    0.506    0.025    0.509    0.025 step1_works.py:18(find_readers)
       20    0.098    0.005    0.165    0.008 step1_works.py:10(count_titles)
   120000    0.067    0.000    0.067    0.000 {method 'get' of 'dict' objects}
       20    0.018    0.001    0.018    0.001 encoder.py:207(iterencode)
     6000    0.003    0.000    0.003    0.000 {method 'append' of 'list' objects}
```

How to read it:

- `ncalls`: how often was it called?
- `tottime`: the time in this function **itself**, in seconds.
- `cumtime`: the time with everything that it calls.

Sort by `tottime` to find the hard worker. Sort by `cumtime` to find out who gives the orders.

`find_readers` needs 0.506 of 0.695 seconds. Nobody had suspected it. The line is harmless to look at:

```python
if member not in readers:
```

`readers` is a **list**. To answer "is it in there?", Python looks at one entry after the other. With 300 members, that is up to 300 looks, for each of 6,000 loans.

The repair:

```python
return list(dict.fromkeys(member for _, member in loans))
```

A **dictionary** finds a key in one step, however many there are. And it keeps the order in which the keys arrived.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_71_profiling.measure
```

Our computer: 6 cores, 14 GB of memory, Python 3.14.4.

| Part | Time |
|---|---|
| `count_titles` | 2.16 ms |
| `find_readers` | **24.97 ms** |
| `find_readers`, repaired | 1.26 ms |

| Four visitors at once | Served each second | p50 | p99 |
|---|---|---|---|
| Before | 35 | 73.6 ms | 423.6 ms |
| Guessed | 33 | 77.9 ms | 424.0 ms |
| **Measured** | **212** | **9.8 ms** | **110.3 ms** |

One line of code, and six times as many visitors.

Now `count_titles` is the slowest part. There is **always** a slowest part. Stop when your goal from lesson 70 is reached.

### A load test for a real app

[library.py](library.py) has a small load tester with threads. It calls a function directly, so you see only the calculation. For a whole app, with network and database, use a finished tool. **k6** and **Locust** are well known. We have not installed them here. Whatever you use:

- **Test a copy, never the real library.** A load test is an attack that you have ordered yourself. And never test the server of somebody else.
- **Use as much data as in real life.** With three books, every question is quick.
- **Run the test from another computer**, if you can. Otherwise the tester takes the processor away from the app.
- **Warm up first.** The first requests open connections and fill caches.
- **Turn the limit from lesson 52 off for the test.** Otherwise you measure how quickly you say 429.
- **Raise the load step by step**, until p95 leaves your goal. This number is what your app can carry.

### Where is the time in a web app?

Often not in Python. A profiler for Python sees only that the program **waits** for the database. Then ask the tools from part C: the log of slow questions (lesson 47), the number of questions (lesson 33), and `EXPLAIN ANALYZE` (lesson 41).

## 7. Trade-offs

| Tool | What it costs | When not to use it |
|---|---|---|
| `cProfile` | The program is clearly slower while it runs | In the real library, for all visitors |
| A stopwatch around one part (`timeit`) | You must know already which part | To search |
| Load test | Needs a copy with much data, and time | For each small change |

There are also profilers that look at the running program only from time to time, for example 100 times each second. They are called **sampling profilers**, and disturb much less. **py-spy** is one for Python. It can even look at a running server.

**When not to repair at all:** a report that runs once each night may need a minute. Quick code is often harder to read. Pay this price only where somebody waits.

## What changed in the Smart Library

Nothing. Its slow parts were questions to the database, and we have found them in part C, with the same method.

## Remember

- Do not guess. Measure, repair **one** thing, measure again.
- The profiler says where. The load test says whether it helped.
- A repair can never save more than the part needed before.
- `x in list` looks at each entry. `x in dictionary` looks once.
- Stop when the goal is reached.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [Python: The Python Profilers](https://docs.python.org/3/library/profile.html)
- [Python: Time complexity](https://wiki.python.org/moin/TimeComplexity), about lists and dictionaries
- In a second run of [measure.py](measure.py), the three versions served 34, 30 and 190 visitors each second.
- [test_lesson.py](test_lesson.py) checks the claims, also that the profiler names `find_readers`.
