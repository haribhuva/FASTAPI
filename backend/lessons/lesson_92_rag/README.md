# Lesson 92: RAG, with citations and "I don't know"

After this lesson "Ask the Librarian" answers questions from our own books, and names its sources.

## 1. The problem

A visitor asks: "Which of your books tells me who teaches Mowgli?" A language model has read half of the internet. But it has never seen **our** shelves. So it does what it always does: it writes something that sounds right. It may name a book that we do not have, or that does not exist at all.

You cannot train a model again for every new book. That would be far too expensive.

## 2. First principles

In an exam, there are two kinds of questions. Without a book, you must know everything by heart. In an **open-book exam**, you may look it up, and you only need to read and write.

We give the model an open book. This is called **RAG**, "retrieval-augmented generation". In plain words: first find, then write.

1. **Find.** Look for the passages that fit the question (lesson 90).
2. **Show.** Put them into the prompt, with the question.
3. **Write.** The model answers from them, and says which passage it used.

```mermaid
flowchart LR
    Q[question] --> F["find<br/>passages"]
    F -->|nothing near enough| N["'I found nothing'"]
    F -->|up to 4| P["prompt:<br/>rules + passages + question"] --> M[model] --> C{"does it name<br/>a real source?"}
    C -->|yes| A[answer + sources]
    C -->|no| N
```

A **passage** is a piece of a text, about one paragraph. In other books, it is called a **chunk**. We cut long texts because an embedding of a whole book is a mix of everything, and because we pay for each token.

**In the library:** the librarian goes to the shelf, opens the book, reads the page, and answers with a finger on the line.

**Where this picture stops being accurate:** the model can put its finger on a line and still say something else. So the visitor must be able to look.

## 3. Make it work

```bash
uv run python -m lessons.lesson_92_rag.step1_works
```

```text
OUR RULES: You are the librarian of a small library. ...

<sources>
<source number="1">
The Jungle Book by Rudyard Kipling. The boy Mowgli grows up with wolves in India. The bear Baloo teaches him the law of the jungle. The tiger Shere Khan wants to kill him.
</source>
</sources>
Who teaches Mowgli the law of the jungle?

ANSWER: The bear Baloo teaches him the law of the jungle. [1]
```

There is no magic in it. The prompt is only text: our rules, the sources and the question. (We show only the first line of the rules here. All of them stand in `RULES` in [app/ask.py](../../app/ask.py).) The numbers in the boxes let the model name its source: `[1]`. This is a **citation**.

(Our pretend model takes the sentence that has the most words of the question. A real model writes its own sentence.)

## 4. Make it break

```bash
uv run python -m lessons.lesson_92_rag.step2_breaks
```

```text
Yes! Take "The Complete Car Book" from 1987, chapter 4 [1].
```

We have no book about cars. [step2_breaks.py](step2_breaks.py) asked anyway, without a source. The answer has a title, a year, a chapter and even a citation. All of it is invented. We play the model here, but real ones do exactly this. It is called a **hallucination** (lesson 84).

## 5. Make it right

[app/ask.py](../../app/ask.py) has three walls:

**1. No source, no question.** If no passage is near enough, we do not even ask the model:

```python
if not passages:
    return NO_ANSWER
```

It is the best wall. It costs nothing, and no clever words can get past it, because the model is not asked at all.

**2. The model may give up.** The rules say: "If the sources do not answer the question, write only the word NOTHING." Without this way out, it must invent something.

**3. No real source, no answer.** We look for the numbers in brackets:

```python
if not sources or len(sources) < len(named):
    return NO_ANSWER
```

An answer without a number is not shown. An answer with the number 9 is not shown either, if there were only 4.

```bash
uv run python -m lessons.lesson_92_rag.step3_better
```

```text
The bear Baloo teaches him the law of the jungle. [1] ['The Jungle Book']
I found nothing about this in our books. []
I found nothing about this in our books.
```

### What this does not prove

We check that source 1 **exists**. We do not check that it really **says** this. So the answer always brings the text of its sources, and the page should show it. Then the visitor can look with their own eyes. And the page must say that an AI wrote the answer.

### Try it

Start the app, log in, and send `POST /ask` in `/docs`:

```json
{"question": "Which book is about an orphan in India?"}
```

If you get "I found nothing", there are two possible reasons. Perhaps the books were not read yet: `uv run python -m app.read_books`. Or your books are from an earlier lesson. Then their field `about` is still empty. Log in as a librarian, and give Kim a text with `PUT /books/{book_id}`, such as "An orphan boy grows up in Lahore. He travels across India with an old lama." Then run `read_books` again.

## 6. Make it fast, and cheap

How long should a passage be? [measure.py](measure.py) joins the texts of our twelve practice books (lesson 90) into one, and cuts it in different ways. Is the right place among the two best passages?

| Longest passage | Found, fake embedder | Found, real embedder | Tokens we send (real) |
|---|---|---|---|
| 60 letters | 88% | 100% | 52 |
| 150 | 88% | 100% | 63 |
| 400 | 100% | 100% | 183 |
| 1,000 | 100% | 100% | 441 |
| 3,000 | 100% | 100% | 537 |

Be careful with this table. There are only 8 questions, and the whole text is short. With 3,000 letters there is only one passage, so of course it is always found. What we can see: **long passages cost more**, and very short ones may lose what belongs together. The app uses at most 400 letters, and at most 4 passages. In the table, this is the shortest length that found everything with both embedders. (One very long sentence may be longer, because we never cut inside a sentence.) For your own texts, measure it yourself.

Each passage begins with the title and the author of its book, because "He dies in the end" alone helps nobody.

## 7. Trade-offs

| Way | Good for | Bad for |
|---|---|---|
| The model alone | Common knowledge, writing | Your own facts, new facts |
| RAG | Many texts that change often | Questions about everything at once: "How many books are sad?" |
| Put all texts into the prompt | A few pages | Money and time, with many texts |
| Train a model further | A style or a form | Facts. They change, and there is no source |
| A normal question to the database | "How many?", "Which date?" | Free questions |

If the search finds the wrong passage, the best model cannot help. So **most work in RAG is work on the search**.

## What changed in the Smart Library

- `POST /ask`: an answer, `found`, and the sources with their text. Only for members, because each question costs money.
- `POST /ask/stream`: the same as a stream (lesson 88).
- The question may have at most 500 letters.
- Answers are remembered for ten minutes (lesson 96).
- The metric `library_ai_answers_total` counts: `answered`, `nothing_found`, `no_source` and more.

## Remember

- RAG: first find, then write.
- Without a good passage, do not ask the model.
- Allow it to say "I don't know".
- Check the citation, and show the source.
- A citation is no proof. The visitor must be able to look.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [Lewis and others, 2020: the work that gave RAG its name](https://arxiv.org/abs/2005.11401)
- [test_lesson.py](test_lesson.py) and [app/test_ask.py](../../app/test_ask.py) check the claims, with the pretend model. We had no key for a real one.
