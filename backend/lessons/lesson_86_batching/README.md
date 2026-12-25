# Lesson 86: Batching predictions

*Optional. No core lesson needs it.*

After this lesson you can let a model answer many questions together, and you know what that costs each visitor.

## 1. The problem

In lesson 85, each visitor was calculated alone. Now 64 visitors ask at the same time. The model answers one after another, and the queue grows. A larger computer costs money.

But when you look closely, the computer is not busy with calculating. It is busy with **fetching numbers from memory**.

## 2. First principles

To answer one question, the model must bring its whole table of numbers from the memory to the processor. That is slow. The multiplication itself is quick.

If you bring the table once, and use it for 32 questions, you pay the way only once. That is **batching**: do several things together.

**In the library:** the cellar is far away. For each wish, you could walk down. Or you wait a moment, collect the wishes of a few visitors, and walk once.

**Where this picture stops being accurate:** you can carry only as many books as your arms allow. A computer has such a limit too, but it is much higher.

## 3. Make it work

```bash
uv run python -m lessons.lesson_86_batching.step1_works
```

| Texts | One by one, for each | Together, for each |
|---|---|---|
| 1 | 1.13 ms | 9.16 ms |
| 8 | 2.26 ms | 0.82 ms |
| 32 | 4.36 ms | 0.90 ms |
| 128 | 11.36 ms | 0.69 ms |

The results are the same, up to tiny differences from rounding. The time for one text falls to less than a millisecond. (The computer was busy with other things too, so the numbers jump. The first one on the right includes some preparation that happens only once. The direction is clear in every run.)

## 4. Make it break

In an API, the questions do not come together. So somebody must collect them. [step2_breaks.py](step2_breaks.py) waits until the box has 32:

```bash
uv run python -m lessons.lesson_86_batching.step2_breaks
```

```text
after one second: 32 have an answer, 8 are still waiting
```

40 visitors came. The last 8 wait for 24 others who perhaps never come. At night, everybody would wait for ever.

## 5. Make it right

[step3_better.py](step3_better.py) goes when the box is full **or** when the time is over:

```python
box = [await self.queue.get()]
try:
    async with asyncio.timeout(self.seconds):
        while len(box) < self.size:
            box.append(await self.queue.get())
except TimeoutError:
    pass
```

The clock starts with the first visitor. So nobody waits longer than 5 ms for others.

```text
40 answers, and the model ran only 2 times
```

Each visitor waits for an `asyncio.Future`. That is an empty envelope: the worker puts the answer in later, and `await` waits until then. `done()` says whether it is closed. It is also closed if the visitor has stopped waiting, for example after an `asyncio.timeout`.

Three more things that are easy to forget:

- **One bad box must not stop the worker.** The error goes to the visitors of this box. Then the worker goes on.
- **The queue has an end.** With 500 waiting, the next one gets an honest "no" (503), as in lesson 74.
- **The calculation runs in a thread**, so that the event loop can collect meanwhile.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_86_batching.measure
```

| Visitors at once | Box | Waits at most | Answers each second | p50 |
|---|---|---|---|---|
| 1 | 1 | 0 ms | 388 | 2.5 ms |
| 1 | 32 | 5 ms | 126 | 7.8 ms |
| 1 | 32 | 50 ms | 19 | 53.0 ms |
| 64 | 1 | 0 ms | 412 | 152.8 ms |
| 64 | 32 | 5 ms | 2,178 | 29.3 ms |
| 64 | 32 | 50 ms | 2,201 | 29.0 ms |

With 64 visitors, batching is five times as fast, and each visitor waits **less**. The box fills up before the time is over, so 50 ms are no worse than 5 ms.

With one visitor, it only harms: they wait for others who do not exist.

So choose the waiting time for the **quiet** hours. In the busy ones, it does not matter.

## 7. Trade-offs

- You win throughput, and you lose latency when few people come (lesson 70).
- The code becomes more difficult. Each process has its own box, so four workers mean four half-empty boxes.
- If you ask a provider, they do the batching. You do not need this lesson for that.
- For work that has time until tomorrow, many providers have a cheaper way for large packages. That is also called "batch", but it is something else: you hand in a file and come back later.

## What changed in the Smart Library

Nothing. But from lesson 90 on, a job makes embeddings for our books. It cuts the text of a book into pieces, and gives all pieces to the model together. That is the simplest kind of batching: the list is there anyway.

## Remember

- Bringing the numbers is expensive, not multiplying. So calculate several together.
- Go when the box is full, or when a short time is over.
- Measure with few and with many visitors. The answer is not the same.
- If you have a list already, no waiting is needed.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [Python: asyncio.timeout](https://docs.python.org/3/library/asyncio-task.html#asyncio.timeout)
- [Claude: batch processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing), the other meaning of the word
- [test_lesson.py](test_lesson.py) checks the claims. The model is pretended, but its calculations are real. We allow numpy only one thread, so that the numbers jump less.
