# Lesson 82: Stateless apps and scaling

After this lesson you can run several copies of your app, and decide between one bigger machine and more machines.

> You need Redis for this lesson: `docker compose up --detach --wait` (lesson 72).

## 1. The problem

Our library becomes popular. One copy of the app is not enough any more, so you start a second one. The proxy gives each visitor to one of the two, in turn.

Then the messages come in:

- "I log in, and with the next click I am logged out. Then I am in again."
- "Your limit says 5 visits. I counted 10."

With one copy, everything was fine. No line of code has changed. What happened?

## 2. First principles

What an app knows **from earlier visits** is called its **state**: who is logged in, who has asked how often, what is in the shopping basket.

If the state is in the memory of one copy, the others do not know it. So:

> **An app is stateless if every copy can answer every visit.** Everything it must remember is outside of it: in the database, in Redis, or with the visitor.

"Stateless" does not mean that there is no state. It only does not live **in the app**.

Such copies can come and go. You may start a third one, stop one, or put a new version in place (lesson 80). Nobody notices.

There are two ways to grow, that is, to **scale**:

- **Up:** one bigger machine, with more cores and more memory. (Also called vertical.)
- **Out:** more machines or more copies. (Also called horizontal.) For this, the app must be stateless.

**In the library:** at a counter, there is one librarian who keeps all loans in their head. A second librarian cannot help: they know nothing. If the loans are in a common book, anybody can sit at the counter.

**Where this picture stops being accurate:** at the counter, both librarians sometimes wait for the book. That happens in software as well. You will see in part 6 that this is the real limit.

## 3. Make it work

[library.py](library.py) has a small app. It keeps logins and the limit from lesson 52 in its memory. First, one copy:

```bash
uv run python -m lessons.lesson_82_scaling.step1_works
```

```text
one copy, after the login: [200, 200, 200, 200, 200, 200]
visits that the limit of 5 let through: 5
```

## 4. Make it break

The same app, and two copies:

```bash
uv run python -m lessons.lesson_82_scaling.step2_breaks
```

```text
two copies, after the login: [401, 200, 401, 200, 401, 200]
visits that the limit of 5 let through: 10
```

Only every second visit finds the login. And each copy counts to 5, so together they let 10 through.

The first mistake is loud. The second one is **silent**: nobody complains about a limit that is too generous. With ten copies, somebody who guesses passwords has ten times as many tries.

## 5. Make it right

Both facts move to Redis. The code of the visits hardly changes. Only the place is another one.

```bash
uv run python -m lessons.lesson_82_scaling.step3_better
```

```text
two copies, after the login: [200, 200, 200, 200, 200, 200]
visits that the limit of 5 let through: 5
after a restart of all copies: 200
```

The last line is a present: because the copies know nothing, a restart loses nothing.

### Counting together is a race

A bucket needs two steps: **look** how many tokens there are, then **write** one less. Between them, another copy could look too. Both would take the same last token. This is the lost update from lesson 39.

In the database, one `UPDATE` with a condition helped. Here, it is a small **script** that Redis runs. While it runs, Redis does nothing else. So nobody can come in between. From [app/limits.py](../../app/limits.py):

```lua
local old = redis.call('HMGET', KEYS[1], 'tokens', 'since')
...
tokens = math.min(size, tokens + (now - since) * each_second)
...
redis.call('HSET', KEYS[1], 'tokens', tokens, 'since', now)
```

The language is called Lua. You need not learn it. It is the same calculation as in lesson 52, written in another language.

Three details:

- **Whose clock?** Two machines never have exactly the same time. So the script asks the clock of Redis.
- **Which name?** `bucket:pair:` and a fingerprint (SHA-256). The address and the email do not stand in Redis in plain text. Somebody who already suspects an address can still calculate its fingerprint, and compare. So it hides, but it is no perfect secret.
- **What if Redis is gone?** Then each copy counts alone again, as before. The limit becomes softer, and the library stays open. That is **our** choice. For a bank, it might be the wrong one.

### A list for your own app

Look for everything that lives longer than one visit:

| What | Where is it in our library | Fine with several copies? |
|---|---|---|
| Logins | Database (lesson 54) | Yes |
| Idempotency keys | Database (lesson 40) | Yes |
| Best books | Redis (lesson 72) | Yes |
| Limits for visits and logins | Redis, since today | Yes |
| The lock against a stampede (lesson 73) | Memory | Yes: at most one question for each copy, and not one for each visitor |
| Metrics (lesson 77) | Memory | Yes: Prometheus asks each copy, and adds up |
| Numbers for the security alarm (lesson 67) | Memory | **Only half.** With two copies, the alarm rings later. Better count in the place where all logs come together |

The usual surprises in other apps: uploaded files on the own disk, a dictionary as a "quick cache", and tasks that each copy starts every hour. With three copies, the letter goes out three times.

### More copies of our app

```bash
docker compose -f compose.yaml -f compose.internet.yaml --profile app up --detach --wait --scale app=3
```

(Not run here, because this computer has no Docker.) (A later release with `deploy/release.sh` keeps the number.) The proxy from lesson 79 finds the new copies by itself. Think of the connections: 3 copies with a pool of 5 need 15 (lesson 46).

## 6. Make it fast

Do four copies serve four times as many? [measure.py](measure.py) tries it. Each visit needs 4 ms of calculation in the copy. In the second column, it also needs 2 ms of something that **only one visit at a time** can do. It stands for a lock in the database.

```bash
uv run python -m lessons.lesson_82_scaling.measure
```

Our computer has 6 cores. Visits served in each second:

| Copies | Only own work | With a common database |
|---|---|---|
| 1 | 249 | 140 |
| 2 | 500 | 283 |
| 4 | 993 | 362 |
| 6 | 1355 | 382 |

On the left, more copies help almost until the last core. On the right, six copies bring hardly more than four. If each visit needs 2 ms alone, there can never be more than 500 in a second, with a thousand copies as well. This is Amdahl's law from lesson 71 again.

**Copies multiply only what is in the app. The database stays one.** So look first at what the visits wait for (lesson 71). If it is the database, more copies make it **worse**: more connections for the same work. Then an index (lesson 41), the cache (lesson 72) or a bigger database machine helps.

And counting together? In the memory, a visit costs 0.004 ms. In Redis, it was between 0.7 and 1.0 ms. Almost all of this is the way there and back. For most apps it is little. But it is not nothing.

### Up or out?

| | Up: a bigger machine | Out: more machines |
|---|---|---|
| Change of the code | None, or more workers (lesson 78) | The app must be stateless |
| If one machine dies | Everything is closed | The others go on |
| The end | The biggest machine that one can buy | The part that all share |
| Good for | The database, and the beginning | The app |

**Our advice:** begin with one machine and two copies. If it is too slow, measure. Then take a bigger machine. That is one evening of work, and often lasts for years. Go to several machines when you need it, or when the library must not close if one of them dies.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| State in the database | Slower than memory | For numbers that change with each visit |
| State in Redis | One more helper, and it may forget | For what must never be lost |
| State with the visitor (a JWT, lesson 54) | You cannot take it back | For logins that must end at once |
| The proxy always sends a visitor to the same copy ("sticky") | If this copy goes, its visitors are logged out | As a real solution. It only hides the problem |

## What changed in the Smart Library

- [app/limits.py](../../app/limits.py): with Redis, all copies count together. Without it, each one alone.
- The question to Redis runs in a thread, because the middleware is `async` (lesson 19). It has ten threads of its own. So it can still say "too many" when all others wait for the database.
- [app/cache.py](../../app/cache.py) has `common_memory()`: an own client with an own fuse (lesson 75).
- [app/test_shared_limits.py](../../app/test_shared_limits.py) lets two "copies" count at the same time.

## Remember

- State belongs outside of the app.
- If every copy can answer every visit, copies may come and go.
- Two copies with their own counters are twice the limit.
- Copies do not make the database faster.
- First measure, then up, then out.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [The Twelve-Factor App: Processes](https://12factor.net/processes)
- [Redis: Scripting with Lua](https://redis.io/docs/latest/develop/programmability/eval-intro/): "Redis guarantees the script's atomic execution"
- [Docker: docker compose up --scale](https://docs.docker.com/reference/cli/docker/compose/up/)
- [test_lesson.py](test_lesson.py) starts real copies, and checks the numbers of parts 3, 4 and 5.
