# Lesson 99: Evaluating and monitoring AI features

After this lesson you can say with numbers whether a change made the AI better or worse.

## 1. The problem

You change one word in the rules. You try one question. The answer looks good. So you release it.

A week later, members complain: "It never finds anything any more." Which change was it? Nobody knows. With normal code, a test would have turned red. But what do you test here? The answer sounds different each time, and there is no single right one.

## 2. First principles

A teacher does not judge a class by one question to one pupil. They write an **exam**: the same questions for everybody, with clear rules for the points.

We do the same:

1. **A list of questions**, with what a good answer needs. It is called an **evaluation set**.
2. **A rule for "good"** that a machine can check.
3. **Numbers before and after** each change.

And after the release, we go on looking: the exam uses our questions, but members ask others.

**Where this picture stops being accurate:** a pupil who gets 100% knows the subject. A program that gets 100% on 16 questions has only answered these 16.

## 3. Make it work

[app/ask_questions.json](../../app/ask_questions.json) has twelve books and 16 questions. For each one, we know which book holds the answer. For four of them, **no** book does:

```json
{"question": "How can one fight a vampire?", "book": "Dracula"},
{"question": "What is the capital of Peru?", "book": null}
```

Do not forget this second kind. "I don't know" is also a right answer.

```bash
uv run python -m app.check_answers
```

```text
model: fake, embedder: fake-1
  not good: Which family has five daughters who should marry?
  not good: A scientist creates a monster. Which book is it?
right book found   100%
right book named   83%
rightly no answer  100%
good answers       88%
```

We count three things, because each one points to another place:

| Number | If it is low, look at |
|---|---|
| Right book found | The search: embedder, passages, border |
| Right book named | The rules, or the model |
| Rightly no answer | The border, or a model that wants to please |

The **border** is `near_enough` from lesson 90: the lowest similarity that still counts as an answer.

Here the search is perfect, and the pretend model is weak. It only compares words. With the real embedder (`LIBRARY_AI_MEANING=local`), we got 100% everywhere, also with the pretend model. A real model was not tried.

Note what we do **not** check: whether the text itself is right. We check only the source. That is a rough measure, but a machine can do it, and it is the same each time.

## 4. Make it break

Somebody thinks: "The border is too strict. More books, better answers!" and takes it away.

```bash
uv run python -m lessons.lesson_99_evaluation.step2_breaks
```

```text
the one question that I tried: good
what I did not see: {'right book found': 1.0, 'right book named': 0.8333333333333334, 'rightly no answer': 0.0, 'good answers': 0.625}
```

The one question was fine. But now the library has an answer to the brakes of a car.

## 5. Make it right: compare question by question

```bash
uv run python -m lessons.lesson_99_evaluation.step3_better
```

```text
better: []
worse:
   How do I repair the brakes of my car?
   What is the capital of Peru?
   Which taxes must a company pay?
   Explain the offside rule in football.
```

A change may repair three questions and break three others. The sum stays the same. So look at the list, and not only at the percent.

**Let a machine watch.** `app.check_answers` ends with an error if fewer than 80% are good. So it stands in our checks (lesson 80), with the pretend model: free, and always the same. It finds mistakes in **our** code. Before you change the model or the rules, run it with the real model by hand. That costs a few cents.

A real model does not always answer the same. Run it several times, and look at the worst run, too.

## 6. Use it to decide

Where should the border be? For the real embedder, we chose 0.53 (lesson 90). For the fake one, it is 0.2. Both numbers stand in [app/meaning.py](../../app/meaning.py). This is why:

```bash
uv run python -m lessons.lesson_99_evaluation.measure
```

| Border, fake | Found | Rightly no answer | Good |
|---|---|---|---|
| none | 100% | 0% | 62% |
| 0.1 | 100% | 75% | 81% |
| **0.2** | 100% | 100% | 88% |
| 0.3 | 92% | 100% | 88% |
| 0.4 | 67% | 100% | 75% |

| Border, real | Found | Rightly no answer | Good |
|---|---|---|---|
| none | 100% | 0% | 75% |
| 0.45 | 100% | 75% | 94% |
| **0.53** | 100% | 100% | 100% |
| 0.6 | 92% | 100% | 94% |
| 0.7 | 33% | 100% | 50% |

You see the balance: a low border answers everything, and a high one finds nothing.

**But be careful.** We chose the border with these questions, and then measured with the same ones. That is like a pupil who saw the exam before. The 100% is too good. For a real decision, you need two lists: one to choose with, and one that you touch only at the end. And 16 questions are few. One alone is 6%. Start with 20, and grow to some hundreds.

## 7. After the release

### Numbers

The metrics (lesson 77) know nothing about the content, and still tell a lot:

| Metric | What it tells |
|---|---|
| `library_ai_answers_total` by `result` | `nothing_found` grows: members ask for things that we do not have, or the search is broken |
| The same, `no_source` | The model stopped naming its sources. Did the provider change something? |
| The same, `refused` and `gave_up` | The model does not want to, or runs in circles |
| `library_ai_tokens_total` | The money |
| `library_ai_seconds` | The patience of your visitors |

Look at the **share**, and not at the number. "30% found nothing" says more than "412 times".

### What members say

A button "Was this helpful?" is cheap. Few people press it, mostly angry ones. But each bad case is a good new question for your list. This is how the list grows.

### Reading what they ask

Questions are private. We log no text (lesson 67). If you need examples, ask the members first, remove names, and delete them soon.

### A model as a judge

You can let a second model judge: "Does this answer say what the source says?" It can check the text, which our rule cannot. But it costs money, and it makes mistakes. So first compare it with the judgment of people, for some 50 answers. If the two do not agree, do not use it.

## Trade-offs

- A simple rule is rough, but quick, free and always the same. A person judges best, and is slow and expensive.
- A list with only easy questions makes you happy and blind. Take real ones, also with mistakes in them.
- Do not aim for 100%. If you reach it, your questions are too easy.

## What changed in the Smart Library

- `uv run python -m app.check_answers`, with [ask_questions.json](../../app/ask_questions.json).
- A step in [deploy/github-checks.yml](../../deploy/github-checks.yml) runs it for every change.

## Remember

- One question proves nothing. Ask all of them, each time.
- "I don't know" is also a right answer. Test it.
- Three numbers, because each one points to another cause.
- Compare question by question.
- After the release, look at the shares. Each complaint is a new question.

Now try the [exercises](EXERCISES.md). Then answer the review quiz in the [roadmap](../../ROADMAP.md), and build [checkpoint F](../checkpoint_f/README.md).

## Sources and checks

- [Claude: define success and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
- [test_lesson.py](test_lesson.py) checks the claims with the fake embedder. The table with the real one was measured on our computer.
