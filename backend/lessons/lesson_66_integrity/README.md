# Lesson 66: A08 Software or Data Integrity Failures

After this lesson you can notice when somebody has changed your data on its way, and you never run code from a file.

> The "evil" parcel in this lesson only prints one line.

## 1. The problem

A partner library sends us its new books each month, as a file. Our program reads the file, and fills the shelves.

One day, the library owns two million copies of "Dune". And a week later, somebody else's program is running on our server. Both came in **the parcel**.

## 2. First principles

**Integrity** means: the data is still the same as when the right person made it. Two questions belong to it:

1. **Who** made this, and has it been changed since?
2. If I open it, is it only **data**, or can it **do** something?

For the first question, a hash is not enough. Everybody can calculate a hash, so an attacker changes the parcel and calculates a new one. We need a **signature** (lesson 54): a value that only somebody with the **key** can make. It is also called a seal, or a MAC (message authentication code).

For the second question, there are two kinds of files:

- **Data only**: JSON, CSV. In them are texts and numbers.
- **Building plans**: Python's **pickle** is one of them. It can save almost every Python object. To rebuild it, pickle **calls functions**, and the file says which ones. So whoever writes the file decides what our server calls.

**In the library:** a parcel arrives. First we look at the seal. Only the partner has this stamp. If it is broken, we do not open the parcel. If it is good, we take the books out, and look at them too: also a friend can pack something wrong.

**Where this picture stops being accurate:** a parcel with a broken seal lies there, and does nothing. A pickle works the moment you open it. There is no "carefully having a look".

## 3. Make it work

[step1_works.py](step1_works.py) packs with pickle, and puts a hash next to it as a control number.

```bash
uv run python -m lessons.lesson_66_integrity.step1_works
```

```text
63 bytes, control number 2eb3eb153abe ...
[{'title': 'Dune', 'copies': 2}, {'title': 'Emma', 'copies': 1}]
```

The control number finds damage: if one byte falls over on the way, it does not match.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) is a stranger. They need no key, because there is none.

```python
class Evil:
    def __reduce__(self) -> tuple:
        return print, ("--- a stranger's code runs on our server ---",)
```

Python asks `__reduce__`: "how shall I rebuild this object?" The answer is a function, and what to give it. Here it is `print`. It could be any other function, also one that runs commands.

```bash
uv run python -m lessons.lesson_66_integrity.step2_breaks
```

```text
changed parcel: [{'title': 'Dune', 'copies': 2000000}]
--- a stranger's code runs on our server ---
```

```bash
TRY=step1_works uv run pytest lessons/lesson_66_integrity
```

```text
2 failed, 6 passed
```

## 5. Make it right

From [step3_better.py](step3_better.py). The order is important:

```python
def unpack(parcel: bytes, seal: str) -> list[dict]:
    if len(parcel) > MOST_BYTES:
        raise BadParcelError("The parcel is too large")
    if not hmac.compare_digest(make_seal(parcel).encode(), seal.encode()):
        raise BadParcelError("The seal is wrong")
    # Only now we look inside. JSON holds texts and numbers, and never code.
    return [book.model_dump() for book in Books.validate_json(parcel)]
```

1. **The size**, before we calculate anything.
2. **The seal**, over exactly the bytes that arrived, before we read them. `hmac` mixes the parcel with our key. `compare_digest` always takes equally long (lesson 56).
3. **The content**, with Pydantic. A good seal says **who** packed it. It does not say that the content makes sense. (`TypeAdapter` is Pydantic for things that are no model, here a list of books.)

```bash
uv run python -m lessons.lesson_66_integrity.step3_better
```

```text
[{'title': 'Dune', 'copies': 2}, {'title': 'Emma', 'copies': 1}]
changed content: The seal is wrong
a new control number: The seal is wrong
```

And never open a pickle that comes from outside. The Python documentation says so too, in a red box. That is also true for packages that use pickle **inside**: some files with AI models are pickles.

### One hole is left: the same parcel twice

An attacker cannot change the parcel. But they can send **the same one again**, with its good seal. Then we have 4 copies of "Dune" instead of 2. This is called a **replay**. The medium exercise closes it.

### Where else this matters

- **Our own packages**: `uv.lock` has a hash for each file (lesson 61). There, the hash is enough, because it comes to us by another way than the file.
- **Data that a browser brings back**: a cookie, a hidden field, a price. The visitor can change all of it. Sign it, or better, keep it on the server.
- **Notes from other services** (webhooks), such as "this has been paid". Serious services sign them. Check the signature, or everybody can tell you that they have paid.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_66_integrity.measure
```

| Work, for a parcel with 20,000 books (669 kB) | Time |
|---|---|
| Check the seal | 6.5 ms |
| Read and check the content | 65 ms |

(6 cores, Python 3.14.4, best of five.) The seal costs a tenth of the reading. And a forged parcel costs us **only** the seal, because we never read it.

## 7. Trade-offs

| Way | Good | Bad |
|---|---|---|
| Only a hash next to the data | Finds damage | Does not stop anybody |
| HMAC, one common key | Quick and simple | Both sides can make seals. If one side loses the key, both have a problem |
| Two keys: a private one signs, a public one checks | The checker cannot forge | A little more work (hard exercise) |

Pickle for your own files on your own computer is fine, as long as nobody else can write there. But JSON is usually as good, and also other languages can read it.

## What changed in the Smart Library

Nothing. We searched: the app never uses pickle, `eval` or YAML. What comes back from visitors is checked by Pydantic. The number for the next page (lesson 44) has no signature. It needs none, because it opens nothing that the visitor may not see anyway.

## Checklist

- [ ] No pickle, `eval` or `exec` for data from outside.
- [ ] Data from partners has a signature. It is checked **before** reading.
- [ ] The content is checked after the signature.
- [ ] The same message cannot count twice.
- [ ] Prices, roles and owners never come from the browser.

## Remember

- A hash finds accidents. A signature finds attackers.
- First the seal, then the content.
- A pickle is a program, and not a file with data.
- A good seal says who sent it, and not that it is true.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [OWASP Top 10:2025, A08 Software or Data Integrity Failures](https://owasp.org/Top10/2025/A08_2025-Software_or_Data_Integrity_Failures/)
- [Python: pickle](https://docs.python.org/3/library/pickle.html), with the warning at the top
- [Python: hmac](https://docs.python.org/3/library/hmac.html)
- [test_lesson.py](test_lesson.py) checks the claims.
