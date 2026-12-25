# Lesson 93: Hybrid search and reranking

*Optional. No core lesson needs it.*

After this lesson you can join two searches, and you can show with numbers whether it was worth it.

> You need PostgreSQL with pgvector (lesson 90).

## 1. The problem

Lesson 90 finds "a boat trip". But a member remembers only one name from a book: "Stapleton". The search by meaning finds nothing. A name says little about what a text is about, so this search often misses it. The word stands in the text, and we do not see it.

## 2. First principles

There are two kinds of memory. One person says: "It was something with the sea." Another says: "Somebody was called Stapleton." You need both.

- **Search by words** (full-text search): good with names, numbers and rare words.
- **Search by meaning**: good with descriptions.
- **Hybrid search** asks both, and joins the lists.

How do you join them? One search says 0.06, and the other one says 0.84. These are different measures, like metres and kilos. You cannot add them. But you can compare the **places**: first, second, third.

**Reciprocal rank fusion** (RRF) does that. Each place gives points: the first one `1/61`, the second one `1/62`. Whoever stands high in both lists wins.

## 3. Make it work

PostgreSQL can search for words, too. From [step1_works.py](step1_works.py):

```python
text = func.to_tsvector("english", Passage.text)
wanted = func.to_tsquery("english", " | ".join(re.findall(r"[^\W_]+", words)))
```

`to_tsvector` turns a text into a list of word stems. So "whales" and "whale" are the same. `|` means "or". And we let only letters and digits through, because `&`, `|` and `!` are commands in `to_tsquery`.

```bash
uv run python -m lessons.lesson_93_hybrid.step1_works
```

```text
hunted whales: ['Moby-Dick']
Shere Khan: ['The Jungle Book']
a boat trip: []
```

## 4. Make it break

Now only by meaning:

```bash
uv run python -m lessons.lesson_93_hybrid.step2_breaks
```

```text
Baskerville: [] <- wrong
802701: [] <- wrong
Stapleton: [] <- wrong
Shere Khan: ['The Jungle Book']
Van Helsing: ['Dracula']
Bennet: [] <- wrong
```

## 5. Make it right

From [step3_better.py](step3_better.py):

```python
for titles in lists:
    for place, title in enumerate(titles, start=1):
        points[title] = points.get(title, 0) + 1 / (60 + place)
```

The 60 makes the difference between the first and the second place small. So being in **both** lists counts more than one first place. The number comes from the paper that invented it.

### Reranking

We can look at the few best ones again, slowly and exactly. This is called **reranking**. It is like applying for a job: first somebody looks at a hundred letters quickly, and then talks to five people for an hour.

A real reranker is a model of its own. It reads the question and the text **together**. Ours is only a small stand-in: it compares sentence by sentence, and looks for the exact words. It shows where the step belongs, and not how good a real one is.

## 6. Make it better: measure

12 questions: 6 describe something, 6 hold a name or a number. Is the right book in the first place? In the first three?

```bash
uv run python -m lessons.lesson_93_hybrid.measure
```

With the **fake** embedder:

| Search | Descriptions, 1st / first 3 | Names, 1st / first 3 | All, 1st / first 3 |
|---|---|---|---|
| Words | 17% / 17% | 100% / 100% | 58% / 58% |
| Meaning | 50% / 100% | 33% / 33% | 42% / 67% |
| Both | 33% / 100% | 100% / 100% | 67% / 100% |
| Both, reranked | 50% / 83% | 100% / 100% | 75% / 92% |

With the **real** embedder:

| Search | Descriptions | Names | All |
|---|---|---|---|
| Words | 17% / 17% | 100% / 100% | 58% / 58% |
| Meaning | 50% / 83% | 50% / 50% | 50% / 67% |
| Both | 33% / 67% | 100% / 100% | 67% / 83% |
| Both, reranked | 33% / 83% | 100% / 100% | 67% / 92% |

What do we learn?

- **Both together win over all questions.** This is clear in both tables.
- **But not everywhere.** For descriptions, the first place became worse. A common word brings wrong books into the list. For "cooking for the family", the word "family" stands in the text of The Hound of the Baskervilles. So this book moves in front of the cookbook.
- **Our reranking** helps in one place and harms in another. With so few questions, one of them is already 8%. Nobody should build something on such a small difference.

This is the real lesson: without the table, we would have said "hybrid is better", and left out half of the truth.

## 7. Trade-offs

- Two searches need twice the work, and more code to care for.
- `to_tsvector` needs to know the language. For large tables, it also needs a **GIN index**. It knows for each word in which rows it stands, like the list of words at the end of a book.
- A reranker model costs time or money for each question.
- For RAG, the first four count, and not the first one. The model reads all of them.
- Start with one search. Add the second one when your test questions show a gap.

## What changed in the Smart Library

Nothing. `GET /books?q=` finds letters in the title and author, and `GET /books/by-meaning` finds meanings. The visitor chooses. For `POST /ask`, the test questions of lesson 99 show no gap yet. If you want to try it there: `run` in [app/check_answers.py](../../app/check_answers.py) accepts another search.

## Remember

- Words find names. Meaning finds descriptions.
- Never add scores of two searches. Join their places.
- Rerank only the best few.
- Test questions decide, and not the fashion.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [PostgreSQL: full text search](https://www.postgresql.org/docs/16/textsearch.html)
- [pgvector: hybrid search](https://github.com/pgvector/pgvector#hybrid-search)
- [Cormack, Clarke and Büttcher, 2009: reciprocal rank fusion](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf)
- [test_lesson.py](test_lesson.py) checks the claims with the fake embedder. The table with the real one was measured on our computer.
