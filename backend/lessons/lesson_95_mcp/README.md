# Lesson 95: MCP basics

*Optional. No core lesson needs it.*

After this lesson other assistants can use our library, too, through a small and safe door.

## 1. The problem

In lesson 94, we wrote tools for **our** assistant. Now a colleague would like to ask the library from the editor where they write code. Another one uses a chat program. Each of these programs would need its own piece of code for our library. And our assistant would need its own piece for each other service.

## 2. First principles

Once, every phone had its own plug. Then there was one plug for all.

**MCP**, the Model Context Protocol, is such a plug between assistants and tools:

- A **server** offers tools. We write it once.
- A **client** sits in the assistant. It asks: "What can you do?", and then: "Please do this."

It says nothing about the model. It only says how the two talk.

They can talk in two ways:

- **stdio**: the assistant starts our program on the same computer, and they write to each other through input and output. It is good for one person.
- **Streamable HTTP**: the server runs somewhere, and many use it. Then it needs a login, HTTPS and limits, like every API.

**In the library:** we put up a small counter window with two services. Everybody who speaks the common language can use it. Nobody comes behind the counter.

**Where this picture stops being accurate:** at a real window, you see who stands there. With stdio, the server has the rights of whoever started it.

## 3. Make it work

From [server.py](server.py):

```python
server = MCPServer("Smart Library")


@server.tool(annotations=ONLY_READS)
def find_books(
    words: Annotated[str, Field(min_length=3, max_length=300)],
) -> list[FoundBook]:
    """Find books of the Smart Library by what they are about."""
```

It looks like FastAPI: the types become the shape, and the text becomes the description.

[step1_works.py](step1_works.py) is the client. It starts the server as its own program:

```bash
uv run python -m lessons.lesson_95_mcp.step1_works
```

```text
find_books: Find books of the Smart Library by what they are about.
look_at_shelf: How many copies of a book are on the shelf now?
{'result': [{'book_id': 3, 'title': 'Kim', 'author': 'Rudyard Kipling'}]}
{'title': 'Kim', 'copies': 1}
True Error executing tool look_at_shelf: There is no such book.
```

(You also see a line in which the server logs the failed call.)

The last line is a question for book 99, which we do not have. `True` means: this is an error. In `server.py`, we wrote `raise ToolError("There is no such book.")`. The model gets to read this text, and can correct itself. For all other errors, it sees only that the tool failed, and no details.

**Look out:** with stdio, the normal output belongs to the two programs. A `print` in your server would disturb their talk. Write logs to the error output. `logging` does so by itself.

## 4. Make it break

One tool for everything, so that we never have to write another one:

```python
@server.tool()
def run_sql(command: str) -> list[str]:
    """Run any SQL command in the database of the library."""
```

```bash
uv run python -m lessons.lesson_95_mcp.step2_breaks
```

```text
SELECT name, email FROM members: ["('Asha', 'asha@example.com')"]
DELETE FROM books: []
SELECT count(*) FROM books: ['(0,)']
```

Nobody has to be evil. The model misunderstands "Tidy up the books", and that is enough. Or a text that it reads tells it to (lesson 97).

## 5. Make it right

Two small tools that only read:

```bash
uv run python -m lessons.lesson_95_mcp.step3_better
```

```text
run_sql {'command': 'DELETE FROM books'}: refused
find_books {'words': 'x'}: refused
find_books {'words': 'orphan', 'also_show': 'members'}: fine
look_at_shelf {'book_id': '3; DROP TABLE books'}: refused
look_at_shelf {'book_id': 3}: fine
```

Look at the third line. The server does not refuse the unknown field `also_show`. It **ignores** it. That does no harm here, because the function never sees it. But do not rely on a refusal.

More rules for a server:

- **Give it its own database user** that may only read (lesson 63). Then even a mistake in a tool cannot delete anything.
- `read_only_hint=True` is only a **label** for the client. It protects nothing.
- **Limit the answers**: at most 5 books.
- **No personal data.** You do not know where the assistant sends it.

And if you **use** a server of somebody else: it runs on your computer, with your rights. Its descriptions go into your prompt. So it is like installing a program. Look at who made it, and fix the version (lesson 61).

## 6. What does it cost?

The model reads the descriptions of all tools, in **every** question, even if it uses none:

```bash
uv run python -m lessons.lesson_95_mcp.measure
```

| Tools | Tokens in every question |
|---|---|
| 2 | about 92 |
| 20 | about 920 |
| 200 | about 9,200 |

(We count 4 letters as one token.) With many tools, the model also chooses the wrong one more often. Connect only what you need.

## 7. Trade-offs

| Way | When |
|---|---|
| Tools in your own app (lesson 94) | Only your assistant uses them. Simpler, and the login is there already |
| An MCP server | Several assistants, or the ones of other people |
| A normal API | Programs without a model |

## What changed in the Smart Library

Nothing in `app`. The server lives in this lesson. To let your own assistant use it, tell it this command, to be started in the folder `backend`:

```text
uv run python -m lessons.lesson_95_mcp.server
```

Where you write this is different in each program. Look in its instructions. We tried it only with our own client.

## Remember

- MCP is a plug between assistants and tools. It is no model, and no protection.
- Small tools, that read. Never one that can do everything.
- A label such as "only reads" is not a wall. The rights of the database user are one.
- A foreign server is a foreign program on your computer.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [Model Context Protocol](https://modelcontextprotocol.io) and its [advice for safety](https://modelcontextprotocol.io/specification/latest/basic/security_best_practices)
- [The package for Python](https://github.com/modelcontextprotocol/python-sdk). We use version 2.4.1. In older texts, `MCPServer` is called `FastMCP`.
- [test_lesson.py](test_lesson.py) checks the claims.
