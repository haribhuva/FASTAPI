# Lesson 90: Embeddings and exact search with pgvector

After this lesson visitors find books by what they are about, even if they use quite different words.

> You need PostgreSQL with pgvector. [compose.yaml](../../compose.yaml) has a new image for it. Your data stays. Run `docker compose up --detach --wait`, and then `uv run alembic upgrade head`.

## 1. The problem

A visitor searches for "boat". We have Moby-Dick, a whole book about a ship. But the word "boat" is not in the text. So the answer is: nothing.

Letters are not meaning.

(The programs of this lesson use twelve practice books, such as Moby-Dick and Dracula, from [app/ask_questions.json](../../app/ask_questions.json). They are not in your own library.)

## 2. First principles

In lesson 84, you turned words into lists of numbers. Similar meaning, similar direction. Now we use this for a search:

1. Turn the text about each book into an **embedding**, and save it beside the book.
2. Turn the question into an embedding, too.
3. Take the books whose arrows point in almost the same direction.

The program that turns texts into numbers is an **embedder**. A **vector** is just another word for such a list of numbers.

PostgreSQL does not know this type by itself. **pgvector** is an **extension**: a part that you add to PostgreSQL. It brings the type `vector`, and the sign `<=>` for the **cosine distance**. This is `1 - similarity`. So 0 means the same direction.

```mermaid
flowchart LR
    B[text about a book] --> E[embedder] --> D[("passages<br/>text + vector")]
    Q[question] --> E2[the same embedder] --> S{"smallest<br/>distance"}
    D --> S --> A[books]
```

**In the library:** you do not ask for a title. You say: "Something with the sea", and the librarian goes to the right shelf.

**Where this picture stops being accurate:** the librarian understands you. The embedder only compares numbers.

## 3. Make it work

From [step1_works.py](step1_works.py):

```python
distance = Text.meaning.cosine_distance(FakeEmbedder().question(words))
question = select(Text.title, distance).order_by(distance).limit(most)
```

In Python, we write `cosine_distance`. SQLAlchemy turns it into the sign `<=>`.

```bash
uv run python -m lessons.lesson_90_embeddings.step1_works
```

```text
by word 'boat':    []
by meaning 'boat': [('Moby-Dick', 0.84), ('Treasure Island', 0.34), ('The Time Machine', 0.0)]
```

### Our embedder is a fake

[app/meaning.py](../../app/meaning.py) has two embedders:

- **`FakeEmbedder`** knows about 15 topics from a small cheat sheet: ship, boat, whale and captain belong to "sea". All other words are only words. It is free, quick and always the same. It is good for lessons and tests, and bad for real visitors.
- **`LocalEmbedder`** is a small real model (`bge-small-en-v1.5`). It runs on your own computer, so no text leaves the house. It understands English only.

To use the real one:

```bash
uv sync --group ai
```

Then write `LIBRARY_AI_MEANING=local` into `.env`, and read all books again:

```bash
uv run python -m app.read_books
```

The first time, it downloads about 70 MB. We tried both with the same questions. You see the result in lesson 99. (In our Docker box, only the fake one works. The box may not write any files.)

## 4. Make it break

```bash
uv run python -m lessons.lesson_90_embeddings.step2_breaks
```

```text
brakes of my car: [('The War of the Worlds', 0.1), ('The Secret Garden', 0.09), ('The Time Machine', 0.0)]
whale: [('Treasure Island', 0.09), ('Frankenstein', 0.03), ('Moby-Dick', 0.02)]
```

**First mistake: always an answer.** Nobody has a book about brakes. But "the three nearest" always exist, even if they are far away.

**Second mistake: mixed numbers.** Somebody changed the embedder. Half of the books have old numbers, half have new ones. Each embedder has its own order. Comparing them is like comparing metres with litres. There is no error message. The search only becomes bad, and Moby-Dick is in the last place.

## 5. Make it right

From [app/passages.py](../../app/passages.py):

```python
.where(Passage.made_by == embedder.name)
.where(distance <= 1 - embedder.near_enough)
.order_by(distance, Passage.id)
.limit(most)
```

- **`made_by`**: each row says which embedder made its numbers. We compare only with our own. If you change the embedder, the search finds nothing at first. That is an honest sign: run `read_books`.
- **`near_enough`**: below this similarity, we count it as "no answer". Each embedder needs its own number. We measured ours with the test questions of lesson 99:

| | Right book, lowest | Question without a book, highest | We chose |
|---|---|---|---|
| Real model | 0.58 | 0.48 | 0.53 |

The fake embedder has its own border: 0.2. The output below comes from the fake one, so 0.43 is near enough there.

With the real model, even a question that no book answers has a similarity of 0.48. So do not think "0.5 is half similar". Only the comparison counts.

```text
a captain and a whale: [('Moby-Dick', 0.92), ('Treasure Island', 0.43)]
repair the brakes of my car: []
with the new embedder: []
```

### Who makes the numbers, and when?

A librarian adds a book or changes its text. In the same transaction, we write a job (lesson 83): `read_book`. The worker makes the embeddings. So nobody waits for it, and nothing gets lost.

The worker must run: `uv run python -m app.worker`. Without it, new books are not found by meaning.

What if somebody changes the text while the worker is calculating? The worker looks again before it saves. If the text is another one now, it throws its work away. The change has brought its own job.

## 6. Make it fast

This is an **exact** search: PostgreSQL compares the question with **every** row. How long does that take?

```bash
uv run python -m lessons.lesson_90_embeddings.measure
```

| Texts | Size | The ten nearest |
|---|---|---|
| 1,000 | 2 MB | 4.7 ms |
| 10,000 | 17 MB | 16.8 ms |
| 100,000 | 167 MB | 105.7 ms |

A small library needs nothing more. With ten times as many texts, it takes about ten times as long. When this becomes too slow, there is lesson 91.

If you search only in a part, such as "books for children", put a normal condition in front of it (`WHERE`). Fewer rows, less work.

## 7. Trade-offs

| Search | Good for | Bad for |
|---|---|---|
| By letters (`icontains`, lesson 31) | "Dune", a number, a name | Other words for the same thing |
| By meaning | "Something with ships" | Exact names, numbers, and the word "not" |
| Both together | Most things (lesson 93) | It is more code |

- Embeddings take space: 384 numbers are about 1.5 kB for each text.
- A new embedder means: calculate everything again.
- An embedding is not anonymous. From the numbers, one can guess a part of the text. So protect them like the text itself.

## What changed in the Smart Library

- `about` is a new field of a book. New example books have a text. Books that you added in earlier lessons have an empty one, until a librarian fills it in with `PUT /books/{book_id}`. The list of books does not show it, because it can be long. `GET /books/{id}` does.
- The table `passages`, with the type `vector(384)`. SQLite has no vectors. There, Python compares the numbers itself, so all tests run without PostgreSQL.
- `GET /books/by-meaning?text=...`
- The jobs `read_book`, and [app/read_books.py](../../app/read_books.py) for all books.
- `compose.yaml` uses the image `pgvector/pgvector:1.0.0-pg16-trixie`. It is PostgreSQL 16, plus the extension.

## Remember

- An embedding is a meaning as numbers. A search by meaning takes the nearest ones.
- "The nearest" always exists. So say what is near enough.
- Never compare numbers of two embedders. Write down who made them.
- Exact search reads every row. For thousands of texts, that is fine.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [pgvector](https://github.com/pgvector/pgvector) and [pgvector for Python](https://github.com/pgvector/pgvector-python)
- [The model bge-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5)
- We ran everything with PostgreSQL 16.16 and pgvector 1.0.0, without Docker. Later, we also started the new image: the tests of the app pass with it.
- [test_lesson.py](test_lesson.py) and [app/test_passages.py](../../app/test_passages.py) check the claims.
