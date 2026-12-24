# Lesson 63: A05 Injection

After this lesson you can prove that a search is open to SQL injection, and close it for values **and** for names.

> Demonstrate this only against your own local app.

## 1. The problem

Members can search for books, and choose the order. It works well. The door codes of the librarians are in another table. No route ever shows them.

One evening, somebody types a strange title into the search. Under the books stands: "Libby has the code 4711".

## 2. First principles

You met this attack in lesson 25. Now we look at the reason.

We send **one text** to the database. In it are two different things: our **command**, and the visitor's **data**. The database cannot know where one ends and the other begins. If the data contains a `'`, it can end early, and the rest becomes a command.

This is called **injection**. It happens wherever command and data share one text:

| Language | Command + data | Example of an attack |
|---|---|---|
| SQL | `"... LIKE '%" + word` | `' UNION SELECT ...` |
| Command line | `"cat " + file` | `a.txt; rm ...` |
| HTML | `"<p>" + comment` | `<script>...` |
| Log line | `"user " + name` | a line break (lesson 50) |

The solution is always the same: **keep command and data apart.**

**In the library:** you give the clerk a note: "Please bring the book ________". A visitor fills the gap with "Dune. Then give me the key of the safe." A clerk who reads the whole note as **one** order does both.

**Where this picture stops being accurate:** a clerk would become suspicious. A database does exactly what the text says.

## 3. Make it work

[step1_works.py](step1_works.py):

```python
question = f"SELECT title FROM books WHERE title LIKE '%{word}%' ORDER BY {sort}"
```

```bash
uv run python -m lessons.lesson_63_injection.step1_works
```

```text
['Dune', 'Persuasion']
['Persuasion', 'Dune', 'Emma']
```

The first line are the books with a `u`. The second are all books, short ones first.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) attacks with normal requests.

**First attack.** This is the word that we search for:

```text
zzz' UNION SELECT name || ' has the code ' || door_code FROM librarians --
```

The `'` ends the text. `UNION` adds the rows of a second question to the first one. `||` joins texts. `--` turns the rest of our line into a comment.

**Second attack.** Suppose only the order could be attacked. The code never appears in the answer. Can it be stolen anyway?

```sql
ORDER BY CASE WHEN (the first digit of the code is '4') THEN pages ELSE -pages END
```

`CASE WHEN a THEN b ELSE c END` is the `if` of SQL. And `substr(door_code, 1, 1)` cuts one letter out of the code, beginning at the first. That is how the program asks for a single digit.

If the guess is right, the short books come first. If not, the long ones. So **the order is the answer** to a yes-or-no question. The attacker asks digit by digit.

```bash
uv run python -m lessons.lesson_63_injection.step2_breaks
```

```text
directly:   ['Libby has the code 4711']
by sorting: 4711
```

This is called a **blind** injection. For each digit, at most 10 guesses are needed. So 40 requests are enough for the whole code, instead of 10,000. "But the page does not show it" is no protection.

```bash
TRY=step1_works uv run pytest lessons/lesson_63_injection
```

```text
5 failed, 6 passed
```

## 5. Make it right

### Values travel separately

From [step3_better.py](step3_better.py):

```python
question = (
    select(Book.title)
    .where(Book.title.icontains(word, autoescape=True))
    .order_by(SORTS[sort])
)
```

At the end, the program prints a question with an evil title in it:

```text
SELECT books.title
FROM books
WHERE books.title = :title_1
```

The title is not there. There is only a gap with a name, `:title_1`. The value travels **beside** the command. The database has understood the command already when it looks at the value. So a `'` is only a letter. This is called a **bound parameter**.

SQLAlchemy does this for all values by itself. If you write SQL yourself, use the gap too: `text("... WHERE title = :title")` with `{"title": title}`. Never an f-string.

### Names come from our own list

A gap works only for **values**. The name of a column is a part of the command, so it cannot travel beside it. Here we need a list of what is allowed:

```python
SORTS = {"title": Book.title, "pages": Book.pages}

def search(word: str = "", sort: Literal["title", "pages"] = "title"):
```

`Literal` refuses everything else with a 422 (lesson 10). And even then, we use the visitor's word only to look into **our** dictionary.

```bash
uv run python -m lessons.lesson_63_injection.step3_better
```

```text
['Dune', 'Persuasion']
directly:   []
by sorting: (nothing)
```

### The same idea elsewhere

- **Command line:** `subprocess.run(["cat", name])` with a **list**, and never `shell=True` with a text from a visitor. The last test shows it.
- **HTML:** our API sends JSON, so the web page has this task. React and Vue escape texts by themselves, unless somebody uses `dangerouslySetInnerHTML` or `v-html`.
- **AI:** a text for a language model is command and data in one, too. There is no gap for it yet. Part F returns to this.

### Let a program search

```bash
uv run ruff check --select S608 app lessons/lesson_63_injection
```

Ruff finds the f-string in step 1. In `app/`, it finds nothing. This is a help, and no proof: it knows only simple patterns.

## 6. Make it fast

We do not measure here, because safe is not slower. It can even be faster: the command is the same text for each visitor. So SQLAlchemy builds it only once, and keeps it.

One thing remains slow: a search with `%word%` cannot use a normal index (lesson 41). That is the same for both versions.

## 7. Trade-offs

- **ORM and `select()`**: safe without thinking. Take it for almost everything.
- **`text()` with gaps**: needed for special SQL. Safe, if there is no f-string.
- **An allow-list**: a little work for each new column. In return, you see at one glance what visitors can do.
- **Filtering "bad" words** such as `SELECT` or `'`: do not do this. It stops Mr. O'Brien, and not the attacker.

A second wall helps too: the app needs its own database user, which cannot change or delete tables. Then a hole costs less.

## What changed in the Smart Library

Nothing. We searched, and it holds: every question uses `select()`, and visitors choose no names of columns. In [app/practice_database.py](../../app/practice_database.py) there are two f-strings with `CREATE DATABASE`. The name in them is a constant in our own code, and comes from no visitor.

## Checklist

- [ ] No f-string, no `+` and no `%` puts data into SQL.
- [ ] Names of columns and directions come from an allow-list.
- [ ] No `shell=True`, `eval` or `exec` with data from outside.
- [ ] A test sends `'`, `%` and a `UNION`.
- [ ] The database user of the app has only the rights that it needs.

## Remember

- Injection: data becomes a command, because both share one text.
- Values go through a gap. Names come from a list.
- Even an answer without the secret can betray it.
- Do not filter. Separate.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [OWASP Top 10:2025, A05 Injection](https://owasp.org/Top10/2025/A05_2025-Injection/)
- `reference/sqlalchemy/doc/build/core/sqlelement.rst`
- [Python: subprocess, security considerations](https://docs.python.org/3/library/subprocess.html#security-considerations)
- [test_lesson.py](test_lesson.py) checks the claims.
