# Lesson 87: Calling an LLM safely

After this lesson your app can ask a language model, and stays healthy if the model is slow, broken or expensive.

## 1. The problem

You want an LLM for "Ask the Librarian". It is far too large for your computer. So you ask a **provider** over the internet. With its package, that is three lines of code.

And with these three lines, your app now depends on a stranger who

- sometimes needs 20 seconds,
- sometimes says "too busy",
- sends a bill for each question,
- and reads what your visitors wrote.

## 2. First principles

For our app, an LLM is another service, as in lesson 74. All old rules are valid: a time limit, few new tries, a fuse. Three things are new:

1. **Slow is normal.** A database needs milliseconds. An LLM needs seconds.
2. **Every try costs money**, also the one that nobody waits for any more.
3. **A 200 does not mean a good answer.** It can be cut off, or refused.

And one wish: lessons and tests should cost nothing, and always give the same result. So we need a **fake** that we can put in place of the real one.

The solution for this is old (lesson 24): the app speaks with **our own** small description of a model. Behind it is the fake or the real one.

```mermaid
flowchart LR
    A[our app] --> C["CarefulModel<br/>seats, fuse, numbers"]
    C --> F[FakeModel]
    C --> R[ClaudeModel] --> P((provider))
```

## 3. Make it work

```bash
uv run python -m lessons.lesson_87_calling_llm.step1_works
```

```text
You said: Hello!
in 17, out 5, stopped: finished
```

From [app/llm.py](../../app/llm.py), shortened:

```python
@dataclass(frozen=True)
class Prompt:
    rules: str
    messages: list[dict[str, Any]]
    most_tokens: int = 4_000


@dataclass(frozen=True)
class Reply:
    text: str
    tokens_in: int
    tokens_out: int
    stopped: Stopped = "finished"


class Model(Protocol):
    name: str

    def answer(self, prompt: Prompt) -> Reply: ...
```

- A **prompt** is everything that the model gets to see. The `rules` come from us (many call them the "system prompt"). The `messages` are the talk, in order. Each one is a dictionary: `{"role": "user", "content": "Hello!"}`. `role` says who spoke: `user` is our side, and `assistant` is the model. To show the model its own earlier answer, add a message with the role `assistant`, and then a new one with the role `user`.
- `most_tokens` is a limit: the model may write at most so many tokens. Then it is cut off. Without this limit, you cannot say what a question costs at most.
- `stopped` says **why** it ended. Always look at it. `finished` is the normal end. `too_long` means: cut off in the middle. `refused` means: the model does not want to answer, for example because it finds the question dangerous. `bad_shape` belongs to lesson 89, and `wants_tools` to lesson 94.
- **`Protocol`** says: every class that has a `name` and a method `answer` like this one fits. It does not have to inherit anything. (The real `Model` has one more method, `stream`. It comes in lesson 88.) It does not have to inherit anything.

[app/fake_llm.py](../../app/fake_llm.py) is the fake. It understands nothing. It has a few simple rules, so that our code gets something to work with. In a test, you can tell it what to say: `FakeModel(["Hello", AiNotReadyError("down")])` answers "Hello" the first time, and raises the error the second time. Afterwards, `model.prompts` holds all prompts that it got.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) asks without a time limit, for as many as there are. 60 visitors ask, and the model needs 5 seconds. Then somebody wants to see the list of books. That has nothing to do with AI.

```bash
uv run python -m lessons.lesson_87_calling_llm.measure
```

| | Answers | The list of books came after |
|---|---|---|
| No limits | all 60 got a 200 | 4,346 ms |
| With seats | 10 got a 200, 50 got a 503 | 14 ms |

A `def` route holds a thread while it waits. There are 40 of them (lesson 20). When 40 visitors wait for the model, the **whole library** stands still.

## 5. Make it right

All of this is in [app/llm.py](../../app/llm.py).

### Seats

```python
if not self.seats.acquire(blocking=False):
    raise AiNotReadyError("all seats are taken")
```

At most 10 visitors ask the model at the same time. The next one gets an honest 503 at once. `blocking=False` is important: whoever waited for a seat would hold a thread too.

### Only one model for all

The seats help only if **all** use the same object. Our first version made it with `lru_cache`, as we do with the settings. Then we ran this measurement, and 49 of 60 visitors came through, not 10.

The reason: the package of the provider needs a few seconds until it is loaded. In this time, several threads came at once. `lru_cache` has no lock, so each of them made its **own** model with its own ten seats. No test had found it. [app/once.py](../../app/once.py) has a lock around it. And the app makes the model when it **starts** (lesson 85).

### Patience and tries

The package of the provider does this for us:

```python
self.client = anthropic.Anthropic(
    api_key=key or None,
    base_url=address,
    timeout=PATIENCE,
    max_retries=MORE_TRIES,
)
```

- Without `timeout`, this package waits **10 minutes**. We take 20 seconds.
- It tries again only after errors that may pass: 429, 5xx, a broken line. A wrong key (401) does not get better by asking again.
- We allow **one** more try. So in the worst case, a visitor waits a little more than 40 seconds.

After five failures in a row, the fuse from lesson 75 blows. Then nobody asks for 10 seconds.

### Every error becomes our error

`ClaudeModel` turns all errors of the package into an `AiNotReadyError`. The visitor sees 503 and "The library is open as usual". The reason stands only in our log.

### The key

A key for an LLM is like a password with a bank account behind it.

- It stands in `.env` as `LIBRARY_AI_KEY`, and never in the code (lesson 12).
- `SecretStr` hides it when somebody prints the settings.
- Never send it to a browser. The browser asks **our** app, and our app asks the provider.
- Set a limit for the money in your account at the provider, too.

### Do we need the real one at all?

No. `LIBRARY_AI_PROVIDER=fake` is the default. Everything in Part F works with it.

If you want the real one, write this into `.env`:

```text
LIBRARY_AI_PROVIDER=claude
LIBRARY_AI_KEY=your key from platform.claude.com
```

From then on, **each question costs money, and its text goes to the provider**. Tell your members so, before they write something private.

**We could not test this with the real service**, because we have no key here. [app/test_llm.py](../../app/test_llm.py) uses the real package, but against a pretend server on our own computer ([app/pretend_claude.py](../../app/pretend_claude.py)). It answers in the form that the documentation describes.

## 6. Make it fast

You cannot make the model itself faster. What helps:

- **Ask for less.** Each written token takes time. "At most 120 words" helps more than any trick.
- **A smaller model**, if the task is easy. Then test whether the answers are still good (lesson 99).
- **Show the beginning at once.** That is the next lesson.
- **Do not ask twice** (lesson 96).

## 7. Trade-offs

| | Fake | Provider | A model on your own computer |
|---|---|---|---|
| Quality | none | best | depends on the size |
| Price | nothing | for each token | the machine, also at night |
| Private data | stays here | goes to the provider | stays here |
| For | tests, lessons | most apps | secret data, or very many questions |

Our seats hold a thread each. With `async def` and the async client of the package, hundreds could wait without threads. But our database code is not async (lesson 35), and hundreds of questions at once would be expensive anyway. So 10 seats are enough for us.

## What changed in the Smart Library

- New: [app/llm.py](../../app/llm.py), [app/fake_llm.py](../../app/fake_llm.py), [app/once.py](../../app/once.py), and [app/pretend_claude.py](../../app/pretend_claude.py) for tests.
- The package `anthropic`, and the settings `LIBRARY_AI_PROVIDER`, `LIBRARY_AI_MODEL` and `LIBRARY_AI_KEY`.
- The log has a line for each question: the model, the tokens, the seconds. Never the text.

## Remember

- An LLM is a slow, expensive stranger. Give it a time limit, a fuse and a few seats.
- Always set the most tokens. Always look at why it stopped.
- Shared things are made once. Under load, "once" needs a lock.
- Tests never ask the real one.
- The key stays on the server.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [Claude: Python SDK](https://platform.claude.com/docs/en/cli-sdks-libraries/sdks/python) (timeouts, retries, errors) and [stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)
- [Python: functools.lru_cache](https://docs.python.org/3/library/functools.html#functools.lru_cache): the function may be called more than once if another thread comes before the first call has finished
- [test_lesson.py](test_lesson.py) and [app/test_llm.py](../../app/test_llm.py) check the claims.
