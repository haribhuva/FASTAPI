# Lesson 3: Functions, type hints, exceptions and your first test

After this lesson you can write a small function and prove that it works.

This is the first lesson where you write Python. It is longer than the others, so take a
break after section 3 if you like.

## 1. The problem

A library charges 5 rupees for each day a book is late. Ten people work at the desk. Each
one works out the fee in their own way, and some make mistakes.

Then the fee changes to 6 rupees. Nine people hear about it.

We need **one** rule, in one place, that everybody uses. We also need to know that the
rule is right, and that it says "no" when somebody gives it nonsense.

## 2. First principles

### Values and names

A program works with **values**. Here are the kinds we need today:

| Kind | Python calls it | Example |
|---|---|---|
| Whole number | `int` | `3` |
| Text | `str` | `"Dune"` |
| Nothing | `None` | `None` |
| Several values in order | `list` | `["Dune", "Emma"]` |
| Values with labels | `dict` | `{"isbn": "111", "title": "Dune"}` |

Text goes inside quotes. So `3` is a number, but `"3"` is text that looks like a number.
**This difference causes the failure later in this lesson.**

`dict` is short for **dictionary**. You give it a label, called a **key**, and it gives you
the value. If `book` is the dictionary in the table, then `book["title"]` is `"Dune"`.

A single `=` gives a value a name. The name is called a **variable**:

```python
fee_per_day = 5
```

### Decisions and repetition

`if` does something only when a condition is true. `for` repeats something for each item in
a list:

```python
for title in ["Dune", "Emma"]:
    if title == "Emma":
        print("Found it")
```

- `=` gives a name. `==` asks "are these equal?"
- `<` means "is less than", and `>` means "is more than". `not` turns yes into no.
- Lines such as `for` and `if` end with a colon, `:`. The lines inside them start with
  4 more spaces. In VS Code, the Tab key adds them. The spaces show Python what belongs
  inside.

### Functions

A **function** is a named rule. You give it something, and it gives an answer back.

```python
def late_fee(days_late):
    return 5 * days_late
```

- `def` means "define a rule".
- `days_late` is the **parameter**: a name for what the rule is given.
- `*` means "times".
- `return` hands back the answer, and ends the function at once.

A function can have several parameters, with commas between them:
`def book_label(title, author):`

Writing `late_fee(3)` uses the rule. That is a **call**. The answer is `15`. To **see** the
answer, print it: `print(late_fee(3))`. Without `print`, Python works out the answer but
shows nothing.

**In the library:** a function is an instruction card at the desk. Everybody follows the
same card. Change the card once, and everybody has the new rule.

**Where this picture stops being accurate:** a person reading a card uses common sense. A
function does not. If you give it nonsense, it follows the steps anyway.

## 3. Make it work

Open [step1_works.py](step1_works.py). The first rule is:

```python
FEE_PER_DAY = 5


def late_fee(days_late: int) -> int:
    """Return the fee, in rupees, for a book that is late."""
    return FEE_PER_DAY * days_late
```

| Part | Why it is there |
|---|---|
| `FEE_PER_DAY` | The fee is written once. Capital letters tell readers "this is a fixed setting". |
| `days_late: int` | A **type hint**. It says "I expect a whole number". |
| `-> int` | Another type hint. It says "I give back a whole number". |
| The text in `"""` | A short note for people about what the function does. |

The second rule looks for a book by its **ISBN**, the number that identifies a book:

```python
def find_book(books: list[dict[str, str]], isbn: str) -> dict[str, str] | None:
    """Look at each book in turn until the ISBN matches."""
    for book in books:
        if book["isbn"] == isbn:
            return book
    return None
```

Read the long type hints in pieces. `dict[str, str]` is a dictionary with text labels and
text values. `list[...]` is a list of those. The `|` means "or", so this function gives
back a book **or** nothing.

The last line, `return None`, is reached only if no book matched. A match returns earlier
and ends the function.

Run it:

```bash
uv run python lessons/lesson_03_functions/step1_works.py
```

```text
Fee for 3 days: 15
Book 222: {'isbn': '222', 'title': 'Emma'}
Book 999: None
```

At the bottom of the file, `if __name__ == "__main__":` means "do this part only when
somebody runs this file directly". It lets other files borrow our functions without also
running the examples. Copy that line exactly. You do not need to understand its parts.

## 4. Make it break

A member returns a book 3 days late. The librarian types `3` into a form. Text typed into
a form arrives as **text**, so our function receives `"3"`.

Run [step2_breaks.py](step2_breaks.py):

```bash
uv run python lessons/lesson_03_functions/step2_breaks.py
```

```text
Fee for 3 days, typed into a form: 33333
Fee for -10 days: -50
```

The fee should be 15 rupees. The program says **33333**.

Why? In Python, a number times text means "repeat the text". So `5 * "3"` is `"33333"`.

The second line is wrong too. The library now owes the member 50 rupees.

There was no error message in either case. And the type hint said `int`, so why did it not
help? Because **Python does not enforce type hints when the program runs**. They are notes
for people and for tools that read your code. They are not guards.

## 5. Make it right

### Refuse nonsense

An **exception** is Python's way of saying "I cannot continue normally". You **raise** one
to stop. Here is the repaired rule, from [step3_better.py](step3_better.py):

```python
def late_fee(days_late: int) -> int:
    """Return the fee, in rupees, for a book that is late."""
    # Python does not enforce type hints, so we check at the point of use.
    if not isinstance(days_late, int):
        raise TypeError(f"days_late must be a whole number, not {days_late!r}")
    if days_late < 0:
        raise ValueError(f"days_late cannot be negative, but it was {days_late}")
    return FEE_PER_DAY * days_late
```

- Python ignores a line that starts with `#`. It is a note for people.
- `isinstance(days_late, int)` asks "is this really a whole number?"
- `TypeError` means "the wrong kind of value". `ValueError` means "the right kind, but it
  makes no sense".
- The `f` before the quotes lets us put values inside the text, between `{` and `}`. Adding
  `!r` shows text with its quotes, so you can see that `'3'` is text. A simpler example is
  `f"{title} is late"`, which gives `Dune is late`.

**Why this works:** the check happens before the sum. Text and negative numbers
can no longer reach it.

### Handle a refusal

The code that calls the function can decide what to do. `try` means "attempt this", and
`except` means "if it is refused, do this instead". This part of `step3_better.py` tries two
bad values:

```python
for bad_value in ["3", -10]:
    try:
        print(late_fee(bad_value))
    except (TypeError, ValueError) as problem:
        print("Refused:", problem)
```

The brackets name two exceptions, so either one is handled. `as problem` gives the exception
a name, so that we can print its message.

Always name the exceptions you expect. A bare `except:` catches everything, including your own
mistakes, and hides them.

```bash
uv run python lessons/lesson_03_functions/step3_better.py
```

```text
Fee for 3 days: 15
Refused: days_late must be a whole number, not '3'
Refused: days_late cannot be negative, but it was -10
Book 222: {'isbn': '222', 'title': 'Emma'}
Book 999: None
```

Section 6 explains the two `Book` lines.

### Prove it with a test

How do you know it still works next month, after ten more changes? You could check by hand
every time. Or you could write the check once, and let the computer repeat it.

A **test** is a function that checks another function. We use a tool called **pytest**. Here are
two of the tests from [test_lesson.py](test_lesson.py):

```python
import pytest

from lessons.lesson_03_functions.step3_better import late_fee


def test_three_days_late() -> None:
    assert late_fee(3) == 15


def test_text_is_refused() -> None:
    with pytest.raises(TypeError):
        late_fee("3")
```

- `from A import B` borrows `B` from the file `A`. Dots replace the slashes in the path, and
  `.py` is left out.
- pytest finds functions whose names start with `test_`, and runs them.
- `assert` means "this must be true". If it is not, the test fails.
- `with pytest.raises(TypeError):` means "the next lines must be refused in this way".
- `-> None` means that the function gives nothing back.

Run this lesson's tests:

```bash
uv run pytest lessons/lesson_03_functions
```

The last line should say that they all **passed**. Test files are run with `pytest`, not
with `python`.

When a test fails, pytest marks the reason with an `E`. For example:

```text
E       assert 105 == 100
```

The left side is what the function gave. The right side is what the test expected.

If you open `test_lesson.py`, read only the first four tests. The others use tools you have
not met yet.

A good set of tests checks normal values, the edges (such as `0`), and nonsense.

**The limit:** tests show that the cases you thought of work. They cannot prove that no
other mistake exists.

## 6. Make it fast

`find_book` looks at every book in turn. With two books, nobody notices. With 100,000 books,
finding the last one means looking at all of them.

A dictionary does not search one by one. It uses the key to work out where to look. So we
arrange the books once, with the ISBN as the key:

```python
def build_catalogue(books: list[dict[str, str]]) -> dict[str, dict[str, str]]:
    """Arrange the books by ISBN once, so that each later search is direct."""
    catalogue = {}
    for book in books:
        catalogue[book["isbn"]] = book
    return catalogue
```

- `catalogue = {}` makes an empty dictionary.
- `catalogue[book["isbn"]] = book` stores a book, with its ISBN as the key.
- The long type hint means "a dictionary whose values are themselves dictionaries".

After that, `catalogue.get("222")` gives the book, or `None` if there is no such book.

Measure it yourself:

```bash
uv run python lessons/lesson_03_functions/measure.py
```

One real run on this computer, looking for the last of 100,000 books. A **microsecond** is
one millionth of a second:

| Way of finding the book | Time for one search |
|---|---|
| Before: search the list | 15,814 microseconds |
| After: look in the dictionary | 0.31 microseconds |
| Build the dictionary, once | 41,719 microseconds |

The dictionary itself used 3.7 MB of extra memory.

The dictionary was about 50,000 times faster for each search. But building it took as long
as about three list searches. **So it pays off when you search more than about three
times.**

Your numbers will differ, because they depend on the computer. The last book is also the
worst case for the list. A book near the start is found quickly.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Checking values | More lines to read and maintain | Deep inside the program, when the value was already checked at the entrance |
| Type hints | A little more typing | A throwaway script of a few lines |
| Tests | Time to write, and to update when a rule changes | A quick experiment you will delete. Never skip them for money or access |
| A dictionary | 3.7 MB more memory here, and it must be updated when books change | A short list, or a single search |

Later, a tool called Pydantic will do most of the checking at the entrance for us.

## What changed in the Smart Library

Nothing in `app/` yet. These two rules, the late fee and finding a book, are ideas we will
use when we build it.

## Remember

- A function is one rule in one place.
- `3` is a number. `"3"` is text.
- Type hints inform. They do not enforce.
- Refuse nonsense early, with a clear message.
- A test is a check that you write once and repeat forever.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/python-types.md`, about type hints
- The official Python documentation, checked by running the code on Python 3.14.4
- The table comes from one real run of [measure.py](measure.py). A second run gave similar
  results: 15,981, 0.30 and 40,766 microseconds.
- [test_lesson.py](test_lesson.py) checks the behaviour described above.
