# Lesson 26: Exercises

## Easy: ask across tables

Save this as `my_questions.py` in this folder. Write your SQL in place of the example, once for each question.

```python
from contextlib import closing

from lessons.lesson_26_relationships.step3_better import open_full_library

QUESTION = "SELECT title FROM books"

with closing(open_full_library()) as db:
    for row in db.execute(QUESTION):
        print(dict(row))
```

```bash
uv run python -m lessons.lesson_26_relationships.my_questions
```

1. The titles of all books that Asha has now. (Put a `WHERE` after the joins.)
2. The name of each member with their number of loans. Members without loans should appear too.
3. The titles of all books that nobody has now. (A `LEFT JOIN`, and then `WHERE loans.id IS NULL`.)

## Medium: repair this table

A school keeps its courses like this:

| Student | Student's email | Course | Teacher | Teacher's phone | Grade |
|---|---|---|---|---|---|
| Asha | asha@example.com | Maths | Mr Rao | 555-1 | 2 |
| Asha | asha@example.com | Music | Ms Lee | 555-2 | 1 |
| Ravi | ravi@example.com | Maths | Mr Rao | 555-1 | 3 |

Each course has one teacher, and a teacher may give several courses.

1. Name two things that can go wrong with this table.
2. Write the `CREATE TABLE` commands for a better plan. You need four tables. In which one does the grade belong?
3. Make sure that a student cannot have two grades for the same course.

Run your commands with `executescript` in a small file. No message means that SQLite accepted them. Then test them: switch on the check of foreign keys, add a teacher, a course, a student and a grade, and try to add a second grade
for the same pair. It must be refused.

## Hard: authors

Some books have several authors, and most authors have several books.

In `my_authors.py`, write the SQL for three tables: `books`, `authors`, and a table in between. Then write a function `books_of(db, name) -> list[str]`, which gives the titles by one author, in the order of the alphabet.

In `test_my_authors.py`, test it with "Good Omens", written by Terry Pratchett **and** Neil Gaiman, and "Mort", written by Terry Pratchett alone. Test also that the same pair of book and author cannot be added twice.

```bash
uv run pytest lessons/lesson_26_relationships/test_my_authors.py
```

## Quiz

1. On which side does the foreign key stand when one member has many loans?
2. Why does a many-to-many relationship need a table in between?
3. What is the difference between `JOIN` and `LEFT JOIN`?
4. When is `ON DELETE CASCADE` dangerous?
5. A bill keeps its own copy of the price. Is that a mistake?
