# Lesson 77: Metrics and traces

After this lesson you can see on one page how the whole app is doing, and follow a single slow visit step by step.

## 1. The problem

"Since when is the library slow?" "Which pages?" "Is it all visitors, or only a few?"

The log knows the answer, somewhere in ten million lines. But when something burns, you do not want to read. You want to look at **one** picture.

And when you have found the slow page, the next question comes: in this page, **which step** is slow?

## 2. First principles

There are three ways to watch an app. Each one answers another question:

| | What it is | The question |
|---|---|---|
| **Log** | A line for each event | What happened to **this** visit? |
| **Metric** | A number that is counted all the time | How are **all** visits doing? |
| **Trace** | One visit, with all its steps and their times | **Where** did this visit lose its time? |

You go from one to the next: a metric rings the bell, a trace shows the place, and the log tells the details.

**How do we count percentiles?** In lesson 70 we kept every single time. For ten million visits, that is too much. The trick is to count in **classes**: how many visits took at most 25 ms? At most 50? At most 100? Such a set of counters is called a **histogram**. It has always the same size, however many visits there are.

**A trace** is a tree. Each step is called a **span**. It has a name, a beginning, an end, and it knows inside of which other step it took place.

**In the library:** the metric is the counter at the door. The log is the porter's book. The trace is somebody who walks behind one visitor with a stopwatch.

**Where this picture stops being accurate:** with a histogram, you do not know the exact time of anybody any more. You know only the class.

## 3. Make it work

We use `prometheus-client`. **Prometheus** is a well-known program that visits your app every few seconds, reads a page with numbers, and remembers them. The package makes this page. We have not started Prometheus itself here.

A **counter** is a number that only grows. From [step1_works.py](step1_works.py):

```python
visits.inc()
seconds.inc(needed)
```

[library.py](library.py) has 10,000 visits of one hour.

```bash
uv run python -m lessons.lesson_77_metrics.step1_works
```

```text
# HELP visits_total Number of visits
# TYPE visits_total counter
visits_total 10000.0
...
visit_seconds_total 542.9318110711347
...
average: 54 ms
```

This is the whole page: a name and a number in each line. It is plain text, and you can read it in the browser.

## 4. Make it break

The average is 54 ms. You know since lesson 70 what that is worth.

And you want to know **which** pages are slow. So you add the path as a **label**, a small note on the counter. [step2_breaks.py](step2_breaks.py) does this:

```bash
uv run python -m lessons.lesson_77_metrics.step2_breaks
```

```text
lines on the page: 8678
size of the page:  409 kB
and p99? This page cannot tell us.
```

Each book has its own counter now. Each counter stays in memory **for ever**. And anybody can ask for `/invented-1`, `/invented-2`, and so on, until the memory is full. It is the same hole as in lesson 52.

## 5. Make it right

### Few labels, and classes

From [step3_better.py](step3_better.py):

```python
seconds = Histogram("visit_seconds", "Time of the visits", ["route"], buckets=BORDERS)
...
seconds.labels("/books/{book_id}").observe(needed)
```

The label is the **route**, as it stands in your code, and not the path. You know all its values in advance. The rule: **a label may only have values that you could write on one sheet of paper.** Never numbers of books or members, email addresses, or search words.

```bash
uv run python -m lessons.lesson_77_metrics.step3_better
```

```text
visit_seconds_bucket{le="0.025",route="/books/{book_id}"} 4994.0
visit_seconds_bucket{le="0.05",route="/books/{book_id}"} 9802.0
visit_seconds_bucket{le="0.1",route="/books/{book_id}"} 9802.0
visit_seconds_bucket{le="0.5",route="/books/{book_id}"} 9802.0
visit_seconds_bucket{le="1.0",route="/books/{book_id}"} 9802.0
visit_seconds_bucket{le="2.5",route="/books/{book_id}"} 10000.0
visit_seconds_bucket{le="+Inf",route="/books/{book_id}"} 10000.0
lines on the page: 14
p50: at most 0.05 s
p95: at most 0.05 s
p99: at most 2.5 s
```

`le` means "less or equal", so "at most". 9,802 of 10,000 visits took at most 0.05 seconds. Between 0.1 and 1 second, there is nobody. And then there are 198 visits between 1 and 2.5 seconds. **Two groups**, and no average would show you that.

p99 is the visitor with the number 9,900. They are in the class up to 2.5 seconds.

How does `percentile_from` read this? A `CollectorRegistry` is the box that holds all counters of one page. You ask it with the name of a counter and its labels:

```python
labels = {"route": "/books/{book_id}"}
number = registry.get_sample_value("visit_seconds_count", labels)
inside = registry.get_sample_value("visit_seconds_bucket", {**labels, "le": "0.05"})
```

`number` is 10,000, and `inside` is 9,802. The border `le` is a text. If there is no such class, the answer is `None`. Then the function goes through the borders, and stops at the first one with enough visitors.

And here is the best part: you **can** add up classes. Four copies of the app, four pages: add up the counters, and then read the percentile. With finished percentiles, you could not (lesson 70).

### Follow one visit

For traces, there is a common language, **OpenTelemetry**. A page with three steps, from [library.py](library.py):

```python
with span("borrow"):
    with span("check login"):
        ...
    with span("lend the book"):
        with span("lock member"):
            ...
```

```text
borrow                  139 ms
  check login            10 ms
  lend the book         126 ms
    lock member         120 ms
    save loan             5 ms
  make answer             2 ms
```

You see it at once: the time is lost while waiting for a lock. (Your last numbers will be slightly different.)

If one service asks another one, it sends the number of the trace along in a header, `traceparent`. So the tree grows across several programs. Our number for each request (lesson 50) is a small form of this idea.

### The bell

In lesson 67, the bell rang **inside** the app. Now a program outside can do it: Prometheus reads the page, and knows also when **no** page comes any more. Ring for what visitors feel, for example:

- more than 1 in 100 visits get a 5xx, for five minutes
- p95 is above your goal, for ten minutes

Do not ring for "the processor is at 90%". Perhaps it is simply working well.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_77_metrics.measure
```

Our computer: 6 cores, 14 GB of memory, Python 3.14.4.

| | |
|---|---|
| Count one visit | 5.6 µs |
| Record one span | 71.6 µs |
| Memory with each path as a label | 2,335 kB |
| Memory with one route | **4 kB** |

Counting is nearly free. Spans cost more: a page with 50 questions to the database would need about 3.6 ms more. So with many visitors, one records only a part of the visits, for example 1 in 100. This is called **sampling**.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Many classes | More exact percentiles, but more counters | If you only want to know whether your goal is reached. Then one border at the goal is enough |
| Many labels | They **multiply**: 10 routes × 5 statuses × 4 methods = 200 counters, and each one has all the classes | For everything that visitors choose |
| Traces for all visits | Time and much storage | With many visitors. Take a part |
| Prometheus, a storage for traces, pictures | More programs to look after | For a small app. Begin with the log and one page of numbers |

## What changed in the Smart Library

- [app/metrics.py](../../app/metrics.py) counts each visit in a histogram, with method, route and status. What a visitor invents is counted as `other`. It also counts hits and misses of the cache (lesson 72).
- The numbers have a **door of their own**. Set `LIBRARY_METRICS_PORT=9100`, start the app, and open http://127.0.0.1:9100/metrics. Visitors of the app cannot reach it, because it would tell them how your library is doing.
- Traces are **not** in the app. It has one database and no other services, and the log of slow questions (lesson 47) already names the slow step. With a second service, that would change.

## Remember

- Metric: how are all doing? Trace: where is the time? Log: what happened exactly?
- Count in classes. Then you can add up copies, and still read percentiles.
- A label never holds what a visitor can choose.
- The page with the numbers is not for the public.
- Ring for what visitors feel.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [Prometheus: Metric types](https://prometheus.io/docs/concepts/metric_types/)
- [Prometheus: Histograms and summaries](https://prometheus.io/docs/practices/histograms/)
- [Prometheus: Naming](https://prometheus.io/docs/practices/naming/), about labels with too many values
- [prometheus-client](https://prometheus.github.io/client_python/)
- [OpenTelemetry: Traces](https://opentelemetry.io/docs/concepts/signals/traces/)
- [test_lesson.py](test_lesson.py) and [app/test_health.py](../../app/test_health.py) check the claims.
