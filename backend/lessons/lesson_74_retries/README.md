# Lesson 74: Timeouts, retries, backoff and jitter

After this lesson your app can deal with a slow or tired service, without making its trouble worse.

## 1. The problem

The Smart Library asks another library: "Do you have this book?" Usually this works. But a network is never perfect. Once in a thousand times, the answer gets lost. A second try would help.

So somebody writes: "If it fails, ask again. Five times." It works well for months.

Then the other library has a real problem, for one second. All apps in the city ask again, and again, and again, **all at the same moment**. Now the other library cannot get up any more. Each time it tries, it is run over.

The help has become the attack.

## 2. First principles

When you ask somebody else, three things can happen: an answer, an error, or **nothing at all**. The third one is the worst, because you do not notice it. You wait.

So we need four rules:

1. **An end for waiting** (a **timeout**). After this time, we count it as an error.
2. **A second try** (a **retry**), but only for errors that may pass.
3. **Longer and longer breaks** between the tries (**backoff**). If somebody is exhausted, give them time.
4. **Some chance** in each break (**jitter**). Then the crowd spreads out, and does not come back together.

**In the library:** you telephone, and the line is busy. You do not press "redial" all the time. You wait a minute, then two, then four. And if a hundred people do this, it is good that they do not all look at the same clock.

**Where this picture stops being accurate:** if a person hangs up, the conversation is over. If your app stops waiting, the other side often **goes on working**. It does not know that nobody is listening.

## 3. Make it work

[step1_works.py](step1_works.py) asks up to three times. Our pretend library fails twice, and is then well again.

```bash
uv run python -m lessons.lesson_74_retries.step1_works
```

```text
try 1: busy
try 2: busy
Dune: shelf 3
```

## 4. Make it break

```bash
uv run python -m lessons.lesson_74_retries.step2_breaks
```

```text
no time limit: we waited 1.0 s
a book that does not exist, asked: 5 times
200 visitors, the same wait: 1140 requests, 40 served
at the busiest moment: 200 at once
```

1. **No end.** We waited as long as the other side wanted. It could have been an hour. Meanwhile, a helper thread and perhaps a connection are lost (lesson 46).
2. **Wrong errors.** "We do not have this book" will not change, however often you ask.
3. **The stubborn crowd.** The other library is away for one second. After that, it can answer 100 requests each second, 10 in each tenth of a second. 200 visitors all wait for exactly half a second, and come back together. 10 are served. The others are refused, wait exactly half a second, and come back together...

In the end, 160 of the 200 got nothing. But the library was well for a long time, and **had nothing to do** between the waves.

## 5. Make it right

All of this is in [step3_better.py](step3_better.py).

### Longer breaks, with chance

```python
return [dice(0, min(most, first * 2**n)) for n in range(tries - 1)]
```

- `first * 2**n`: 0.1, then 0.2, 0.4, 0.8, 1.6 seconds. Each time twice as long.
- `min(most, ...)`: but never longer than 5 seconds.
- `dice(0, ...)`: any time between 0 and this value. `dice` is `random.uniform`.

### Which errors?

```python
except BusyError, TimeoutError:
    if wait is None or time.monotonic() + wait > ends:
        raise
    sleep(wait)
```

| Answer | Ask again? |
|---|---|
| No answer in time, connection broken | Yes |
| 429, 503 | Yes. If there is a `Retry-After`, wait so long |
| 500, 502, 504 | Yes, a few times |
| 400, 401, 403, 404, 422 | No. The same question gets the same answer |

### Is it safe to ask twice?

"No answer" does **not** mean "nothing happened". Perhaps the order arrived, and only the answer was lost. So ask again only if a repetition does no harm: for `GET`, or with an `Idempotency-Key` (lesson 40).

### An end for everything together

`in_total` is the most important number. Our own visitor is waiting too. If four tries need two seconds each, they have left long ago. So: a limit for each try, **and** one for all of them.

`in_total` only stops a **new** try. It cannot stop one that is running. So use both limits together: `politely(lambda: within(0.5, ask))`.

### A limit for one try

Each good tool for the network has its own time limit. **Use that one.** In `httpx2`, for example, it is `timeout=2`. Look it up for each tool that you use, because some wait for ever if you say nothing.

Our pretend library has none. So `within` lets a helper thread do the waiting. This helper thread still waits until the end. That is only good enough for a lesson.

```bash
uv run python -m lessons.lesson_74_retries.step3_better
```

```text
Dune: shelf 3
gave up after 0.2 s
longest waits: [0.1, 0.2, 0.4, 0.8, 1.6]
200 visitors, with chance: 826 requests, 200 served
```

All 200 were served, by the same tired library.

## 6. Make it fast

Which of the rules helped? [measure.py](measure.py) plays the same day three times:

```bash
uv run python -m lessons.lesson_74_retries.measure
```

| The break before a new try | Requests | Served | Largest crowd after the trouble |
|---|---|---|---|
| Always 0.5 s | 1,140 | 40 | 200 |
| Doubled each time | 1,140 | 40 | 200 |
| **Doubled, with chance** | **826** | **200** | **35** |

The second line is a surprise. Doubling alone brought **nothing** here! All 200 still come together, only at other moments. The chance does the work.

This is a calculated day and not a real server, so the numbers are the same on each computer.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Short time limit | You give up, although the answer was nearly there | For reports that really need a long time |
| Many tries | More load, exactly when the other side is weak | If your visitor is waiting. Then two or three are enough |
| Chance | Some visitors wait longer than necessary | Never |
| No second try | Small troubles reach the visitor | For things that must not happen twice |

**Tries multiply.** Your app asks three times. The service behind it also asks three times, and the one behind that too. That makes 3 × 3 × 3 = 27 questions to the last one. So try again at **one** place only: directly above the service that refuses.

There are finished packages for this, such as `tenacity` or `stamina`. Now you know what their options mean.

## What changed in the Smart Library

Nothing yet. It does not ask other services. The database has its time limits since lesson 46, and Redis has 0.2 seconds and no second try, because we have something better than waiting: the database. In lesson 87 the app asks an AI model. Then we need all of this.

## Remember

- Never wait without an end.
- Ask again only if the error may pass, and if twice does no harm.
- Longer breaks give the other side time. Chance spreads the crowd.
- Limit each try, and all of them together.
- Try again at one place only.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [AWS: Exponential backoff and jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/). Our way is called "full jitter" there.
- [Google: Site Reliability Engineering, chapter 22](https://sre.google/sre-book/addressing-cascading-failures/), about retries that make trouble worse, and [chapter 21](https://sre.google/sre-book/handling-overload/), about the one place
- [MDN: Retry-After](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Retry-After)
- [test_lesson.py](test_lesson.py) checks the claims.
