# Lesson 85: Serving a small ML model

After this lesson you can put a model into an API so that it answers quickly, and does not disturb the others.

## 1. The problem

A colleague gives you a file: "This is my model. It sees whether a review is good or bad. Put it into the API."

So you write a route. It loads the file and asks the model. On your computer, it works at once. Then ten people use it, and the **whole** library becomes slow. Even the page with the opening hours.

## 2. First principles

**ML** stands for **machine learning**: programs that learn from examples (lesson 84). Using a model has two parts, and they are very different:

| | How often | How long |
|---|---|---|
| **Loading**: read the tables of numbers from the disk | once would be enough | long |
| **Calculating**: multiply and add | for each question | short, but the processor works hard |

You know both already. A thing that is expensive to open, and that everybody shares, belongs in the **lifespan** of the app, like the engine of the database (lesson 16). And work for the processor does not belong on the event loop (lesson 19).

```mermaid
flowchart LR
    F[(file)] -- once, at the start --> M[model in memory]
    V1[visitor] --> T1[thread] --> M
    V2[visitor] --> T2[thread] --> M
```

**In the library:** an expert reads a thick book before the doors open. Then they answer questions from memory. They do not read the whole book again for each visitor.

**Where this picture stops being accurate:** the expert learns something from every visitor. Our model does not change any more.

## 3. Make it work

In [library.py](library.py), we train a small model. It has places for 20,000 words, with a row of 256 numbers for each. It learns from only 20 of them, 10 good and 10 bad ones. What it learns is one more list of 256 numbers, the **weights**. They say how much each number speaks for "good".

```bash
uv run python -m lessons.lesson_85_serving_ml.step1_works
```

```text
the file has 20 MB
0.89 a wonderful and funny book
0.14 boring and much too slow
0.14 not boring at all
0.75 the book has 300 pages
```

The number says how likely the review is good. Look at the last two lines:

- "**not** boring at all" counts as bad. The model has never learned the word "not".
- "300 pages" should be 0.5: "I do not know." It says 0.75, only by accident.

A model always answers. It never says by itself that a question makes no sense.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) makes two mistakes in one line:

```python
@app.post("/mood")
async def mood(review: Review) -> dict[str, float]:
    return {"good": load(FILE).predict(review.text)}
```

It loads the file for each visitor. And it does this in an `async def`, so on the event loop. Meanwhile nobody else gets an answer.

## 5. Make it right

From [step3_better.py](step3_better.py):

```python
def open_model() -> Iterator[ReviewModel]:
    model = load(FILE)
    model.predict("warm up")
    yield model

Model = Annotated[ReviewModel, Depends(open_model, scope="lifespan")]

@app.post("/mood")
def mood(review: Review, model: Model) -> Mood:
```

- **`scope="lifespan"`**: once for each running app. If the file is missing, the app does not start. That is good: you notice it at the release, and not through an angry visitor.
- **`warm up`**: the first calculation is often the slowest. So we do it ourselves.
- **`def`**, not `async def`: FastAPI takes a thread. `numpy` lets the other threads go on while it multiplies large tables. Our calculation is small and takes less than a millisecond, so a thread is fine too. If a model calculates for a long time in pure Python, take a process (lesson 20).
- **"unsure"**: between 0.3 and 0.7, we say honestly that we do not know. This does not catch everything. "The book has 300 pages" got 0.75, so it still counts as good. A model can be wrong and sure.
- **`model: "reviews-1"`** in the answer: if the answers change one day, you see which model gave them.
- **At most 2,000 letters**: longer texts mean more work for us.

### A model file can be a program

Many people save Python objects with `pickle`. Such a file can contain **code**, and it runs while you load it:

```bash
uv run python -m lessons.lesson_85_serving_ml.danger
```

```text
the 'model' has 90 bytes. We only load it:
I am a program, and I am running on your computer!
```

So never load a pickle file from a stranger, also if it is called "model". Our file is an `.npz`: only numbers. With `allow_pickle=False`, numpy refuses everything else. For larger models, the format **safetensors** has the same idea.

And it remains true (lesson 66): know where a file comes from, and compare its hash.

## 6. Make it fast

8 visitors ask the model 400 times. Meanwhile, somebody asks for `/hello` again and again.

```bash
uv run python -m lessons.lesson_85_serving_ml.measure
```

| | Answers each second | p95 of `/mood` | p95 of `/hello` |
|---|---|---|---|
| Load each time, on the event loop | 22 | 375 ms | 386 ms |
| Load once, in a thread | 257 | 41 ms | 16 ms |

The most important column is the last one. `/hello` has nothing to do with the model. Before, it waited just as long.

## 7. Trade-offs

| Way | Costs | When not |
|---|---|---|
| In the app, as here | Each process has its own copy in memory. With 4 workers and a model of 2 GB, that is 8 GB | Large models |
| A service of its own, only for the model | The network, and everything from lessons 74 and 75 | Small models |
| Ask a provider (lesson 87) | Money for each question. The data leaves your house | Secret data, or very many small questions |
| As a job (lesson 83) | The answer comes later | If somebody waits for it |

## What changed in the Smart Library

Nothing. This model is too simple for real reviews. But the same pattern comes back: "Ask the Librarian" loads its model for embeddings once, when the app starts.

## Remember

- Load once, in the lifespan. Then only calculate.
- Calculating is work for the processor: never on the event loop.
- A model always answers. You decide when "unsure" is better.
- A pickle file is a program. Load only numbers.
- Say in the answer which model it was.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/advanced/events.md` (lifespan, with a model as its example)
- [Python: pickle](https://docs.python.org/3/library/pickle.html): "Only unpickle data you trust"
- [numpy.load](https://numpy.org/doc/stable/reference/generated/numpy.load.html)
- [test_lesson.py](test_lesson.py) checks the claims. The numbers depend on the computer.
