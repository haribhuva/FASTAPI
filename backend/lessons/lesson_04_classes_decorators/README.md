# Lesson 4: Classes and decorators

After this lesson you can explain what `@something` does, and why each member's data must
stay their own.

There are two ideas here. In each of sections 2 to 5, classes come first, then decorators.

## 1. The problem

**First problem.** A library has thousands of members. Each has a name and a list of
borrowed books. If names are in one list and books are in another, sooner or later somebody
sorts one list and not the other. Now Ravi's name sits beside Asha's books.

A member's facts belong **together**.

**Second problem.** The manager wants a message each time a rule is used. You have fifty
rules. Do you copy the same line into all fifty? And change all fifty when the
message changes?

An extra step that is the same everywhere should be written **once**.

## 2. First principles

### Classes

Think of a blank membership form. It says what every member has: a name, and a list of
books. A filled-in form is one real member.

- A **class** is the blank form.
- An **object** is one filled-in form, made from the class.
- An **attribute** is one fact on the form, such as the name.
- A **method** is a function that belongs to the form, such as "borrow a book".

**Where this picture stops being accurate:** a paper form only holds facts. An object also
carries its own actions.

### Decorators

In Python, a function is a value, just like a number. You can hand a function to another
function. You can also get a function back.

So we can write a function that takes a rule, and gives back a **new** rule. The new rule
does something extra, then uses the old one. That is a **decorator**. Most decorators work
this way. The end of this lesson shows another kind.

```mermaid
flowchart LR
    A["You call late_fee(3)"] --> B["The wrapper<br/>shows a message"]
    B --> C["The real late_fee<br/>works out 15"]
    C --> D["The wrapper<br/>hands back 15"]
```

The new function around the old one is called a **wrapper**.

**In the library:** a clerk stands in front of an expert. The clerk writes down each
question, passes it to the expert, and passes the answer back.

## 3. Make it work

Open [step1_works.py](step1_works.py). The code shown below leaves out the `import` lines.
They are at the top of the file.

### A class

```python
class Member:
    """One library member and the books they have borrowed."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.borrowed: list[str] = []

    def borrow(self, title: str) -> None:
        self.borrowed.append(title)
```

| Part | Why it is there |
|---|---|
| `__init__` | Python runs this when you make a new object. It fills in the form. |
| `self` | "This particular member". Python passes it in for you. |
| `self.name = name` | Writes the name on this member's form. The dot means "belonging to". |
| `self.borrowed: list[str] = []` | Gives this member a new, empty list. The type hint says it will hold text. |
| `.append(title)` | Adds one item to the end of a list. |

We make a member with `asha = Member("Asha")`. The text `"Asha"` goes to `name` in
`__init__`. We use a method with `asha.borrow("Dune")`. Python then runs `borrow` with
`self` set to `asha`, and `title` set to `"Dune"`.

**Always write `self` first in the `def` line. Never write it in the call.**

### A decorator

```python
def announce(rule: Callable[[int], int]) -> Callable[[int], int]:
    """Wrap a rule so that every use of it is shown."""

    @wraps(rule)
    def wrapper(value: int) -> int:
        print(f"Using {rule.__name__} with {value}")
        return rule(value)

    return wrapper
```

- `Callable[[int], int]` is the type hint for "a function that takes a whole number and
  gives back a whole number".
- `wrapper` is the new function. It is written **inside** `announce`. It shows a message,
  then uses the real rule.
- `return rule(value)` hands the real answer back.
- `return wrapper`, without `()`, hands back the function itself. It does not run it.
- `@wraps(rule)` copies the old name and note onto the new function. Copy this line for now.
  You will see why soon.
- `rule.__name__` is the rule's own name, as text.

When does each part run? `announce` runs **once**, when Python reads the line `@announce`. It
makes `wrapper` but does not run it. `wrapper` runs **each time** somebody calls the rule,
and it remembers which `rule` it was given.

To use the decorator, write its name with `@` above a function:

```python
@announce
def late_fee(days_late: int) -> int:
    return 5 * days_late
```

**The `@` line is only a shorter way to write this:**

```python
late_fee = announce(late_fee)
```

There is no magic. The name `late_fee` now points to the wrapper.

```bash
uv run python lessons/lesson_04_classes_decorators/step1_works.py
```

```text
Asha has: ['Dune']
Ravi has: []
Using late_fee with 3
Fee: 15
```

The message comes before `Fee: 15`, because Python must work out `late_fee(3)` before it can
print that line.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) looks almost the same. It has three small mistakes. Asha
borrows a private book. Ravi borrows nothing.

```bash
uv run python lessons/lesson_04_classes_decorators/step2_breaks.py
```

```text
Ravi has: ['Private medical guide']
Using late_fee with 3
Fee: None
The rule's name is now: wrapper
```

**There is no error message, and everything is wrong.**

### Mistake 1: one shared list

Ravi can see Asha's private book. The list was written like this:

```python
class Member:
    borrowed: list[str] = []
```

It is on the class, not inside `__init__`. Python makes that list **once**, when it reads
the class. Every member then uses the same list. It is like one sheet of paper pinned to
the desk, with everybody writing on it.

In a real app, this shows one person's data to another.

### Mistake 2: the forgotten answer

The wrapper calls the rule, but does not `return` the answer. A function without a `return`
gives back `None`, so the fee is lost.

### Mistake 3: the lost name

The rule's name became `wrapper`, because `@wraps` is missing. Our own message still says
`late_fee`, because it asks the old function, `rule`, for its name. But any tool that asks
`late_fee` for its name now gets `wrapper`. All fifty rules would give the same name.

## 5. Make it right

Open [step3_better.py](step3_better.py).

### Each member owns a list

```python
@dataclass
class Member:
    """One library member and the books they have borrowed."""

    name: str
    # default_factory makes a NEW list for each member, so nothing is shared.
    borrowed: list[str] = field(default_factory=list)

    def borrow(self, title: str) -> None:
        self.borrowed.append(title)
```

`@dataclass` is a decorator that comes with Python. It is placed on a class.

**This looks like mistake 1**, because the lines are directly under `class`. The difference is
`@dataclass`. It reads those lines as **instructions**, and writes an `__init__` for you. That
`__init__` puts a separate `name` and `borrowed` on each object.

- `name: str`, with no `=`, lists an attribute that you must give when you make the object.
- Methods go below the attributes, with the same 4 spaces.
- A dataclass also prints clearly, as you will see below.

`field(default_factory=list)` means "make a new, empty list for every member". We
hand over `list` itself, without `()`, so that it can be called again for each one.

**Why this is safer:** each object gets its own list. And if you forget and write
`borrowed: list[str] = []`, a dataclass refuses at once:

```text
ValueError: mutable default <class 'list'> for field borrowed is not allowed: use default_factory
```

**Mutable** means "can be changed after it is made". A loud error now is better than a
privacy leak later.

### A decorator that fits any function

Our first decorator worked only for rules with one number. This one accepts anything:

```python
def announce[**P, R](rule: Callable[P, R]) -> Callable[P, R]:
    """Wrap any function so that every use of it is shown."""

    @wraps(rule)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print(f"Using {rule.__name__}")
        return rule(*args, **kwargs)

    return wrapper
```

- Here, `*` does not mean "times". `*args` means "all the values, in order".
- `**kwargs` means "all the values given by name". In
  `book_label("Emma", author="Jane Austen")`, the second value goes to the parameter called
  `author`.
- `P` and `R` are only for type hints. They say "the new function takes and returns the
  same things as the old one". You can copy the lines that use them. You do
  not need to memorise them.

```bash
uv run python lessons/lesson_04_classes_decorators/step3_better.py
```

```text
Member(name='Asha', borrowed=['Private medical guide'])
Member(name='Ravi', borrowed=[])
Using late_fee
Fee: 15
Using book_label
Label: Emma by Jane Austen
The rule's name is still: late_fee
```

Ravi's list is empty again. The fee is back, and so is the rule's name.

## 6. Make it fast

We skip this step. A wrapper adds one extra function call, which is tiny beside the work a
web app does. The lesson here is about being correct.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| A class | More structure to read | One simple rule with no facts to remember. Use a function |
| A dataclass | You must learn its few rules | When making an object needs special steps |
| A decorator | The extra work is hidden from someone reading the function | When only one function needs the step. Write it inside that function |

## What changed in the Smart Library

Nothing in `app/` yet. But you can now read the first lines of our real API, which arrives
in lesson 8:

```python
@app.get("/books")
```

You already know the idea. It takes the function below and tells FastAPI, "use this function
when somebody asks for `/books`". There are two differences from ours:

- **It has brackets.** `app.get("/books")` runs first, and gives back a decorator. That
  decorator then takes the function below.
- **It does not wrap.** It writes the function down in a list, so that FastAPI can find it
  later, and hands the same function back.

Both are decorators, because both take the function below and do something with it.

## Remember

- A class is the blank form. An object is a filled-in one.
- In an ordinary class, a list written directly under `class` is shared by every object.
- `@name` above a function means `function = name(function)`.
- A wrapper must return the answer.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/tutorial/first-steps.md`, about the decorator
- `reference/fastapi/docs_src/first_steps/tutorial001.py`
- `reference/fastapi/fastapi/routing.py`, which shows that `@app.get` records the function
  and hands it back
- All output came from real runs on Python 3.14.4. [test_lesson.py](test_lesson.py) checks
  the mistakes and the repairs. Run it with
  `uv run pytest lessons/lesson_04_classes_decorators`. You do not need to read it yet.
