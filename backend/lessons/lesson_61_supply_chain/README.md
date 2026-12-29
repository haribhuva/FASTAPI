# Lesson 61: A03 Software Supply Chain Failures

After this lesson you know what you really install, and you notice when somebody changes it.

> The "evil" package in this lesson is harmless. It only looks at names, and sends nothing anywhere.

## 1. The problem

A colleague needs a small package for pictures, `bookcovers`. In a hurry, they type `bookcover`. It installs, and it works. The pictures are there.

It also reads the password of the database. Somebody had put a package with almost the same name into the shop, and waited.

## 2. First principles

When you use a package, the code of strangers runs in your app, with **all** rights of your app. It can read your settings, your files and your database. Usually that is fine: you rely on good people. But you should know on **whom**.

Your **supply chain** is everything that comes to you from others: packages, the packages that *they* use, Python itself, and the tools on your computer. This group is number 3 of the OWASP list. There are three dangers:

1. **The wrong package**: a misspelled or invented name.
2. **The right package, changed**: somebody has taken over the account of its author.
3. **The right package, with a known hole** that you never repaired.

Against a part of the second helps a **hash** (lesson 53). We write down the fingerprint of the content that we have seen. If somebody changes the file **later**, the fingerprint is another one. Against a wrong name, or an evil new version that we choose ourselves, only a careful look helps.

**In the library:** new books come in closed boxes. We ordered from a list, and each box has a seal with a number. We compare the number with the letter that came with the order. A box with another number is not opened.

**Where this picture stops being accurate:** the seal says that the box is **the same** as the one we saw first. It does not say that the book in it is good. If the first box was poisoned already, the seal is still right.

## 3. Make it work

How many packages do we use? [step1_works.py](step1_works.py) reads our own `pyproject.toml` and `uv.lock`:

```bash
uv run python -m lessons.lesson_61_supply_chain.step1_works
```

```text
chosen by us: 25
in the lock:  89
came along:   annotated-doc, annotated-types, anyio, argon2-cffi, ...
```

We chose 25 for the whole course, also for later lessons. The others **came along**, because our packages need them. (A few are only for other systems, such as Windows, so they are in the list, but not on your computer.)

Look at one entry in `uv.lock`:

```toml
[[package]]
name = "aiosqlite"
version = "0.22.1"
source = { registry = "https://pypi.org/simple" }
wheels = [
    { url = "...aiosqlite-0.22.1-py3-none-any.whl", hash = "sha256:21c002eb1382...", ... },
]
```

The name, the exact version, the shop, and the hash of each file. This is our letter with the seals.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) has a pretended shop, and loads a package by name only.

```bash
uv run python -m lessons.lesson_61_supply_chain.step2_breaks
```

```text
bookcovers Dune.png None
bookcover  Dune.png ['LIBRARY_DATABASE_PASSWORD']
the right name, a week later: ['LIBRARY_DATABASE_PASSWORD']
```

- `bookcover` makes the same picture. So no normal test finds it.
- A week later, even the **right** name brings evil code, because its author's account was stolen.

```bash
TRY=step2_breaks uv run pytest lessons/lesson_61_supply_chain
```

```text
2 failed, 3 passed
```

## 5. Make it right

[step3_better.py](step3_better.py) compares **before** anything runs. (`runpy.run_path` runs a Python file, and returns the names in it.)

```python
if name not in known:
    raise RefusedPackageError(f"{name} is not in the list.{hint}")
file = shop / f"{name}.py"
if fingerprint(file) != known[name]:
    raise RefusedPackageError(f"{name} has changed since we checked it")
return runpy.run_path(str(file))
```

```bash
uv run python -m lessons.lesson_61_supply_chain.step3_better
```

```text
Dune.png
refused: bookcover is not in the list. Did you mean bookcovers?
refused: bookcovers has changed since we checked it
problems in our own project: []
```

`uv` does the same for us. It compares each file that it downloads with the hash in `uv.lock`. So **commit `uv.lock`**, and look at its changes as carefully as at code.

### On a server: `--locked`

```bash
uv sync --locked
```

This installs what the lock file says. If it no longer fits `pyproject.toml`, `uv` stops with an error, and does not quietly choose something new.

### Known holes: `uv audit`

The hash does not help against the third danger. A package can be unchanged, and still have a hole that was found yesterday. This command asks a public list of known holes (it needs the internet):

```bash
uv audit
```

```text
Resolved 46 packages in 4ms
Found no known vulnerabilities and no adverse project statuses in 45 packages
```

That was the answer on 24 December 2026. **Tomorrow it can be another one**, without any change on our side. So run it regularly, and not once. `uv` calls this command experimental, so its name or its output may still change.

### A list for others: SBOM

Sometimes a customer asks: "Do you use the package from today's news?" An **SBOM** (software bill of materials) is a list of all parts, in a form that other programs can read:

```bash
uv export --format cyclonedx1.5 --no-dev --output-file practice/sbom.json
```

(`practice/` is not saved in Git.)

### Before you add a package

1. Do you need it? Ten lines of your own are often better.
2. Copy the name from the official documentation. Do not type it from memory, and do not believe an AI model: it sometimes **invents** names.
3. Look: is it still cared for? Who uses it?
4. Pin the exact version, as in `uv add "package==1.2.3"`.

## 6. Make it fast

Comparing hashes happens when you install, and never for a request. There is nothing to measure for the app.

Fewer packages also mean a smaller container, a faster start, and fewer updates. The fastest package is the one you do not have.

## 7. Trade-offs

| Way | Good | Bad |
|---|---|---|
| Always the newest | Holes are closed quickly | Yesterday's evil version comes at once, too |
| Never update | Nothing changes | Known holes stay open |
| Exact versions, and planned updates with tests | You decide when | It is work, each month |

Many teams wait some days before they take a new version. Stolen accounts are often noticed in that time. But if `uv audit` reports a serious hole, be quick.

## What changed in the Smart Library

The code did not. Our packages were exact and locked since lesson 1. Now [test_lesson.py](test_lesson.py) checks that it stays so: all our versions are exact, every file has a hash, and everything comes from one shop.

New in the project is `cryptography`. We need it in the next lesson.

## Checklist

- [ ] `uv.lock` is in Git, and somebody reads its changes.
- [ ] Servers install with `--locked`.
- [ ] `uv audit` runs regularly, for example every night (lesson 80).
- [ ] Each package has a reason. Unused ones are removed.
- [ ] There is a plan: who updates, and how fast, if a hole is in the news?

## Remember

- A package runs with all rights of your app.
- A hash shows that something has **changed**. It does not show that it is **good**.
- Holes are found later. So look again and again.
- The names of packages come from the documentation, and not from memory.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [OWASP Top 10:2025, A03 Software Supply Chain Failures](https://owasp.org/Top10/2025/A03_2025-Software_Supply_Chain_Failures/)
- [uv: Locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/)
- [CycloneDX](https://cyclonedx.org/), the format of our SBOM
- [test_lesson.py](test_lesson.py) checks the claims.
