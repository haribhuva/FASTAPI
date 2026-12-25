# Lesson 94: Tool calling and agents

After this lesson the assistant can look things up in our library, and it can do no more than you allow.

## 1. The problem

A member asks: "When must I bring my books back?" No book text knows that. It stands in our table `loans`, and it is different for each member.

We could put all loans of the member into every prompt, just in case. And all books, and all rules. That is expensive, and mostly for nothing. Better: the model **asks** when it needs something.

## 2. First principles

A model can only write text. It cannot open a database. So we make an agreement:

1. We give it a list of **tools**: a name, a description, and the shape of the inputs.
2. The model does not answer. It writes: "I would like `my_loans`."
3. **Our code** decides whether that is allowed, does the work, and sends the result.
4. The model goes on. Perhaps it asks for the next tool.

This is **tool calling**. If a model works in such a loop and chooses its own next step, people call it an **agent**.

```mermaid
sequenceDiagram
    participant A as Our app
    participant M as Model
    A->>M: question + list of tools
    M->>A: please use my_loans
    A->>A: allowed? then do it
    A->>M: the result
    M->>A: "Dune is due on 29 March"
```

**In the library:** a new helper sits at the desk, but may not go into the archive. They fill in a slip. You read the slip, and bring the paper, or you say no.

**Where this picture stops being accurate:** you would notice if the helper was tricked by a stranger. The model does not notice (lesson 97).

## 3. Make it work

```bash
uv run python -m lessons.lesson_94_tools.step1_works
```

```text
the model wants: count_books {}
the model says: We have 3 books.
```

The answer of the model has `stopped == "wants_tools"`, and a list `calls`. We send back our result with the `id` of the call. If there are several calls, all results go into **one** message.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) does whatever it is told:

```python
result = getattr(library, call.name)(**call.inputs)
```

```bash
uv run python -m lessons.lesson_94_tools.step2_breaks
```

```text
show_loans({'member_id': 2}) -> ['How to Leave Your Husband']
delete_books({}) -> all gone
books left: []
```

`getattr(library, "show_loans")` is the same as `library.show_loans`. So the model can name any method, and we call it. There are two mistakes in this line, and a third one around it:

1. **The model chooses the member.** Asha asks about Ben, and the model is helpful. This is lesson 58 again, only with a new door.
2. **Every method is a tool**, also those that nobody meant.
3. **There is no end.** The line stands in a `while True`. It runs as long as the model wants, and each round costs money.

## 5. Make it right

From [app/assistant.py](../../app/assistant.py):

```python
class MyLoans(Inputs):
    """No field for a member. The model cannot even ask about somebody else."""
```

```python
class Desk:
    def __init__(self, db, embedder, member_id):  # from the login, not from the model
        self.tools = {
            "find_books": (FindBooks, self.find_books),
            "my_loans": (MyLoans, self.my_loans),
            "suggest_loan": (SuggestLoan, self.suggest_loan),
        }
```

A tool looks like this: `Tool("my_loans", "The books that this member has now, and when to return.", MyLoans)`. These are the name, the description and the class for the inputs.

- **A short list.** What is not in the dictionary does not exist.
- **Who is asking comes from the login.** There is no field for it, so nobody can change it. If the model invents one, `extra="forbid"` refuses the call.
- **The inputs are checked**, like those of a visitor. A mistake goes back as an error, and the model may correct itself.
- **At most 4 rounds and 8 calls.** After that, there is an honest error 502.
- **It changes nothing.** `suggest_loan` only shows a button. The member presses it (lesson 98).
- **The bill** goes to this member (lesson 96).

```bash
uv run python -m lessons.lesson_94_tools.step3_better
```

```text
['my_loans'] []
['find_books', 'suggest_loan'] [Suggestion(book_id=3, title='Kim')]
```

The answer also says which tools were used: `steps`. So a member can see what the assistant has looked at.

### A good description is half the work

The model sees only the name, the description and the fields. "Use it only if they asked to borrow something" helps more than a longer rule somewhere else. If the model takes the wrong tool, first improve the description.

## 6. Make it cheap

A model remembers nothing. So **each round sends everything again**: rules, tools, question, and all results so far.

```bash
uv run python -m lessons.lesson_94_tools.measure
```

| Rounds | Tokens sent, all together | Price, Opus 5.6 |
|---|---|---|
| 1 | 236 | 0.21 cents |
| 2 | 773 | 0.55 cents |
| 4 | 2,751 | 1.58 cents |
| 20 | 61,950 | 27.18 cents |

Five times as many rounds, but about 22 times as many tokens. (Each result has about 200 words here.) So:

- keep results short: 5 books, and only the needed fields,
- set an end for the rounds,
- for long loops, use the cache for prompts that many providers have (lesson 96).

## 7. Trade-offs

| Way | When |
|---|---|
| Normal code | You know the steps. This is nearly always better: quicker, cheaper, the same each time |
| One call to the model | One task: sum up, sort, rewrite |
| Fixed steps with a model in between | You know the order, but one step needs language. `POST /ask` is like this |
| An agent | Nobody knows the steps before, and a mistake does little harm |

An agent is harder to test, and it can surprise you. Take the simplest way that works.

## What changed in the Smart Library

- `POST /assistant` with three tools. The answer has `answer`, `suggestions` and `steps`.
- Nothing in it can lend, change or delete.

## Remember

- The model only asks. Your code decides.
- Never take from the model **who** somebody is.
- A short list of small tools, with checked inputs.
- Every loop needs an end.
- Every round sends everything again.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [Claude: tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)
- [test_lesson.py](test_lesson.py) and [app/test_assistant.py](../../app/test_assistant.py) check the claims. They play the model, so that it surely does the wrong thing.
