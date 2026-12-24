# Lesson 12: Settings and secrets

After this lesson you can keep passwords out of your code, and make a badly set up app refuse to start.

## 1. The problem

The Smart Library will soon run on two computers: yours, and one that real visitors use. Some facts differ between them,
such as the password of the mail service, or how many books one request may ask for.

If these facts are written in the code, two things go wrong:

- You must change the code for each computer.
- Everybody who can read the code can read the passwords. As lesson 2 showed, Git remembers them even after you delete them.

## 2. First principles

Split what the app needs into two parts:

- **Code** is the same on every computer.
- A **setting** is a value that may differ between computers.

A **secret** is a setting that would do harm if other people knew it, such as a password.

So settings must come from **outside** the code. Every operating system offers a way to do this. When a program starts, it
receives a list of named pieces of text, called **environment variables**.

```mermaid
flowchart LR
    A["The terminal"] --> C["Settings<br/>checked at the start"]
    B[".env file"] --> C
    C --> D["The app"]
```

Anything from outside must be checked, as in lesson 10. The best moment is **at the start**, before the first visitor
arrives.

**In the library:** the rule book is the same in every branch. The key to the front door is not printed in it.

**Where this picture stops being accurate:** you can see that a real key is missing from your pocket. A missing setting is
invisible until some code asks for it.

## 3. Make it work

From [step1_works.py](step1_works.py):

```python
class Settings(BaseSettings):
    """Everything that may differ between computers."""

    model_config = SettingsConfigDict(env_prefix="LIBRARY_")

    name: str = "Smart Library"
    max_books_per_page: int = 100
    mail_password: SecretStr
```

`BaseSettings` comes from a package called `pydantic-settings`. In Python code its name has an underscore:
`from pydantic_settings import BaseSettings, SettingsConfigDict`. It works like the `BaseModel` you know, but it fills its
fields from environment variables. `SettingsConfigDict` is the `ConfigDict` of lesson 10, made for settings.

`env_prefix` is text put before each name. So the field `mail_password` is read from `LIBRARY_MAIL_PASSWORD`. This keeps our
names apart from those of other programs.

`mail_password` has no default, so it is **required**. Run the program without it:

```bash
uv run python lessons/lesson_12_settings/step1_works.py
```

It stops, and the end of the message says why:

```text
mail_password
  Field required
```

Now write two settings in front of the command, on the **same line**:

```bash
LIBRARY_MAIL_PASSWORD=not-a-real-password LIBRARY_MAX_BOOKS_PER_PAGE=20 uv run python lessons/lesson_12_settings/step1_works.py
```

```text
Name: Smart Library
Books per page: 20
Mail password: **********
```

The stars come from `SecretStr`, as in lesson 11. There are no spaces around `=`. Settings written this way exist only for this one command.

Do not type a **real** secret like this. Many terminals keep a history of your commands in a file.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) makes three mistakes. It reads settings with `os.environ.get(name)`, Python's basic tool.
That gives you the text, or `None` if there is no such setting.

```bash
LIBRARY_DEBUG=False uv run python lessons/lesson_12_settings/step2_breaks.py
```

```text
Mail password: not-a-real-password
Debug is ON. Private details may be shown to visitors.
The app has started. Everything looks fine.
... three hours later, a member asks for help ...
```

Then it crashes with `TypeError: 'NoneType' object is not subscriptable`.

1. **The password is in the code.** Everybody with a copy of the code has it.
2. **Debug is on, although we wrote `False`.** A **debug** mode shows extra private details, to help the developer find
   mistakes. Visitors must never see them. Settings arrive as **text**. In an `if`, Python treats any text that is not
   empty as true. So the text `"False"` counts as true.
3. **The missing API key is noticed three hours too late.** An **API key** is a password that one program uses with another
   program's service. `API_KEY` was `None` from the start. `API_KEY[:4]` asks for its first
   four characters, and `None` has none. "Not subscriptable" means that you cannot use
   `[ ]` on it. The error does not even name the setting.

## 5. Make it right

[step3_better.py](step3_better.py) describes good settings, exactly as we described good books:

```python
environment: Literal["development", "production"] = "development"
debug: bool = False
max_books_per_page: Annotated[int, Field(ge=1, le=1_000)] = 100
api_key: Annotated[SecretStr, Field(min_length=20)]
```

- `Literal[...]` means "only one of these exact values".
- **Development** is your own computer, where you write the app. **Production** is where real people use it.
- `1_000` is the same number as `1000`. The `_` only makes it easier to read.

Give it three bad settings, and forget the key:

```bash
LIBRARY_DEBUG=maybe LIBRARY_MAX_BOOKS_PER_PAGE=0 LIBRARY_ENVIRONMENT=prod uv run python lessons/lesson_12_settings/step3_better.py
```

It never says "The app has started". It lists all **four** problems at once, each with its name.

Now give it good settings:

```bash
LIBRARY_DEBUG=False LIBRARY_API_KEY=not-a-real-key-1234567890 uv run python lessons/lesson_12_settings/step3_better.py
```

```text
The app has started.
environment='development' debug=False max_books_per_page=100 api_key=SecretStr('**********')
```

This time `False` really is `False`, because Pydantic turned the text into a `bool`.

### An error can leak a secret too

Pydantic's errors normally show the bad value. For a secret that is too short, this printed the secret, although the field
is a `SecretStr`. So the settings of step 3 have one more line, the last one here:

```python
model_config = SettingsConfigDict(
    env_prefix="LIBRARY_",
    env_file=".env",
    # Without this, an error about a bad secret would print the secret.
    hide_input_in_errors=True,
)
```

Now the error says what is wrong, but not what the value was.

These two tools only hide a secret when it is **printed**. The real value is still inside the settings.

When your code really needs the secret, ask for it with `settings.api_key.get_secret_value()`. Use it at once, and do not
print it.

### The `.env` file

Typing settings every time is tiring. With `env_file=".env"`, the app also reads a file called `.env`, with one setting on
each line. Three rules:

- `.env` holds your real values. Git ignores it.
- `.env.example` holds the **names**, with harmless values. Git saves it, so that others know what to set.
- If a setting is in both places, the terminal wins over the file.

The app looks for `.env` in the folder where you start it. We always start from `backend`.

**Spelling mistakes:** an unknown name in the `.env` file stops the app, even a name that does not start with `LIBRARY_`. An unknown name in the terminal is **ignored**,
because the terminal always holds many names that belong to other programs. If a setting seems to do nothing, check its
spelling first.

**If a secret ever leaks**, for example in a commit, deleting it is not enough. Change it at the service that gave it to you,
so that the old one stops working.

**Why it works:** the code describes which settings it needs, the values stay outside, and a bad value stops the app while you
are still watching.

## 6. Make it fast

Reading a file takes time. This function reads the settings once:

```python
@lru_cache
def get_settings() -> Settings:
    """Read the settings once, and then give back the same object."""
    return Settings()
```

`@lru_cache` is a decorator from Python's own `functools`. It remembers the answer of a function. The next call gives back the
remembered answer, and does not run the function again.

```bash
uv run python lessons/lesson_12_settings/measure.py
```

On our computer (6 cores, 14 GB of memory, Python 3.14.4), the middle of 9 rounds was:

| Way | Time for each call |
|---|---|
| Read the file every time | 2,540 microseconds |
| Read it once | 0.20 microseconds |

A microsecond is a millionth of a second. So 2,540 of them are about 2.5 milliseconds. That would be added to **every** request
if we read the file each time.

**The cost:** if you change `.env`, the running app does not notice. Stop it and start it again. `--reload` watches your
Python files, not `.env`.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Settings outside the code | One more thing to prepare on each computer | For values that never differ. Leave those in the code |
| A `.env` file | The secrets are plain text on your disk | In production with important secrets. Hosting companies offer safer places, and lesson 102 returns to this |
| Stopping at the start | One bad setting stops the whole app | When a feature is optional. Give that setting a default |
| Remembering the settings | Changes need a restart | When settings must change while the app runs |

## What changed in the Smart Library

The app has a new file, [app/settings.py](../../app/settings.py), with one setting: `max_books_per_page`.
There is no secret yet, because the app does not need one. We add each setting only when something uses it.

The lowest value here is 10, not 1. `/books` shows 10 books if the visitor does not choose a limit, so the highest limit may
not be smaller than that.

Make your own settings file. Names that start with a dot are normally hidden, and `ls -a` shows them too. First use it to check
that you have no `.env` yet:

```bash
ls -a
```

If there is none, copy the example. `cp` means "copy", and it would replace a `.env` that is already there:

```bash
cp .env.example .env
```

Do not put step 3's `LIBRARY_API_KEY` or `LIBRARY_DEBUG` in this file. The app does not know them, and would stop.

Open `.env` in VS Code, change the last line to `LIBRARY_MAX_BOOKS_PER_PAGE=20`, and start the app:

```bash
uv run uvicorn app.main:app --reload
```

Visit http://127.0.0.1:8000/books?limit=21. The status is 422, because your setting now allows only 20. Then check that Git
ignores your file:

```bash
git check-ignore .env
```

It prints `.env`, which means "yes, ignored". If it prints nothing, stop, and do not commit. Press Ctrl+C to stop the server.

## Remember

- Code is the same everywhere. Settings differ, and live outside.
- Every setting arrives as text. Describe its type.
- Check all settings before the first visitor arrives.
- Commit `.env.example`, never `.env`.
- A leaked secret must be changed, not only deleted.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/advanced/settings.md`, about settings, `.env` and `lru_cache`
- `pydantic-settings` is not in our `reference/` folder. We checked its behaviour by running the installed version, 2.16.4.
- All answers and numbers came from real runs. A second run of [measure.py](measure.py) gave 2,782 and 0.20 microseconds.
- [test_lesson.py](test_lesson.py) checks the behaviour. You do not need to read it yet.
