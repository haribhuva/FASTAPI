# Lesson 70: Latency, throughput, p95 and p99

After this lesson you can describe the speed of an app honestly, and see when somebody else does not.

## 1. The problem

"Our app answers in 60 milliseconds on average." Everybody is content.

But some members complain: "I wait two seconds!" You look at the average again. 60 milliseconds. Are they lying?

No. The average is.

## 2. First principles

There are two different questions about speed:

- **Latency**: how long does **one** visitor wait? We measure it in milliseconds.
- **Throughput**: how many visitors are served **each second**?

They are not the same. A bus has a high throughput and a poor latency. A taxi is the other way round.

One visitor has one latency. A thousand visitors have a thousand of them. To describe them, put them in order, from the shortest to the longest. Then ask at certain places in the line:

- **p50**: the place in the middle. Half of all visitors waited at most so long. It is also called the **median**.
- **p95**: 95 of 100 visitors waited at most so long.
- **p99**: 99 of 100 visitors waited at most so long.

Such a number is called a **percentile**. ("Percent" means "of a hundred".)

**In the library:** a hundred visitors stand in a line, the quickest first. You ask number 50, number 95 and number 99: "How long did you wait?"

**Where this picture stops being accurate:** a visitor stands in the line once. In an app, one page often sends ten or more requests. So one person meets the slow ones much more often than "1 of 100" sounds.

## 3. Make it work

From [step1_works.py](step1_works.py):

```python
in_order = sorted(times)
place = math.ceil(len(in_order) * percent / 100)
return in_order[place - 1]  # Python counts from 0
```

`math.ceil` rounds up. So the answer is always a time that somebody really waited.

There are other ways to calculate a percentile. Some take a value **between** two neighbours. With many visitors, the difference is small.

[library.py](library.py) has the waiting times of an ordinary day: 1,000 visitors. 980 of them wait about 20 milliseconds, and 20 wait about two seconds.

```bash
uv run python -m lessons.lesson_70_latency.step1_works
```

```text
p50:    20.0 ms
p95:    24.7 ms
p99:  2034.5 ms
max:  2474.4 ms
```

Look at p95 and p99. Until visitor 950, everything is wonderful. The trouble is at the end of the line.

## 4. Make it break

```bash
uv run python -m lessons.lesson_70_latency.step2_breaks
```

```text
average of the day:         60.7 ms
visitors near the average: 0 of 1000
average of two p99:       1010.0 ms
p99 of all visitors:        30.0 ms
polite test, p99:           10.0 ms
polite test, over 100 ms: 1 visitor
```

Each of these numbers is calculated correctly. And each one tells something wrong.

1. **The average.** Not a single visitor waited about 60 milliseconds. Most waited 20, and a few 2,000. The average describes a visitor who does not exist.
2. **The average of two percentiles.** One server had 1,000 visitors, and the other one only 10. The average of their two p99 says 1,010 ms. The real p99 of all visitors is 30 ms. **You cannot add percentiles, and you cannot take their average.**
3. **The polite test.** This is the most dangerous one. Our pretend server stops for two seconds. The test sends a request, **waits for the answer**, and only then sends the next one. So during the break, it sends nothing at all. It has one slow answer, and 499 quick ones.

Real visitors are not polite. They come during the break too.

## 5. Make it right

[step3_better.py](step3_better.py) gives each visitor a fixed time of arrival. The visitor comes at this time, even if the server is standing still. And we count from **this** moment:

```python
arrives = number * every
waited.append(answer(arrives) - arrives)
```

```bash
uv run python -m lessons.lesson_70_latency.step3_better
```

```text
count   500.0
p50      10.0
p95    1760.0
p99    1960.0
max    2010.0
over 100 ms: 191 visitors
```

It is the same server and the same break. The polite test found 1 slow visitor. The honest one finds 191.

This mistake has a name: **coordinated omission**. The test and the server have arranged, without wanting to, to leave the bad moments out.

**How to write down a speed:**

- p50, p95, p99 **and** the longest time. Never one of them alone.
- How many requests did you measure? With 50 requests, a p99 is only the slowest one.
- How many visitors came at the same time?
- On which computer?

To join several servers, collect the single times (or count them in classes, as in lesson 77), and calculate the percentile at the end.

## 6. Make it fast

What happens if more and more visitors come? [measure.py](measure.py) starts a real server. It serves only four visitors at once, and each one needs 20 milliseconds.

```bash
uv run python -m lessons.lesson_70_latency.measure
```

Our computer: 6 cores, 14 GB of memory, Python 3.14.4.

| Visitors at once | Served each second | p50 | p99 | Speed × average |
|---|---|---|---|---|
| 1 | 42 | 23.9 ms | 24.2 ms | 1.0 |
| 2 | 83 | 23.9 ms | 26.9 ms | 2.0 |
| 4 | **165** | **23.8 ms** | 27.4 ms | 4.0 |
| 8 | 196 | 40.6 ms | 58.0 ms | 7.9 |
| 16 | 196 | 81.1 ms | 138.6 ms | 15.8 |
| 32 | 194 | 162.3 ms | 299.1 ms | 31.0 |

Read it from the top:

- **Up to 4 visitors**, the throughput grows, and nobody waits longer.
- **At about 200 each second, it is full.** Four places, and 20 ms for each visitor: 4 ÷ 0.020 = 200. More is impossible.
- **After that, more visitors only mean more waiting.** From 8 to 32 visitors, the throughput stays the same, and p50 is four times as long.

The last column is always about the number of visitors. This is a law, and it is called **Little's law**:

```text
visitors inside = visitors each second × average seconds that each one stays
```

Here, for once, the average is the right number.

You have used this law already: in lesson 46, it told us how many connections are busy.

**A warning about this test:** its visitors are polite, as in step 4. Each one asks again only after the answer. That is all right for the question "how much can the server do, with so many people inside?" It does **not** tell you what happens if new visitors keep coming, whether you are ready or not.

## 7. Trade-offs

| Number | What it is good for | When not to use it |
|---|---|---|
| Average | Calculating costs: average × number = total work | To describe what visitors feel |
| p50 | The normal visit | To find trouble |
| p95, p99 | Trouble that many people meet | With few requests. Then chance decides |
| Longest time | Shows that something stood still | As a goal. One bad moment each month spoils it |

**Throughput and latency often work against each other.** If you collect ten orders and carry them out together, you are quicker in total. But the first order waits for the tenth.

**How fast is fast enough?** Decide it before you measure, for example: "p95 of `GET /books` stays below 200 ms, with 50 visits each second." Without a goal, you never know when to stop.

## What changed in the Smart Library

Nothing. You cannot improve what you have not measured. In the next lesson, we look for the slow part.

## Remember

- Latency: how long does one visitor wait? Throughput: how many each second?
- The average can describe a visitor who does not exist.
- Never take the average of percentiles.
- A test that waits politely does not see the worst moments.
- A full server does not get faster with more visitors. Only the line gets longer.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [Python: math.ceil](https://docs.python.org/3/library/math.html#math.ceil)
- [Google: Site Reliability Engineering, chapter 4](https://sre.google/sre-book/service-level-objectives/), about percentiles instead of averages
- [k6: Open and closed models](https://grafana.com/docs/k6/latest/using-k6/scenarios/concepts/open-vs-closed/), about polite tests
- In a second run of [measure.py](measure.py), 4, 8 and 32 visitors gave 158, 196 and 195 each second, with a p99 of 36.1, 57.6 and 300.9 ms.
- [test_lesson.py](test_lesson.py) checks the claims.
