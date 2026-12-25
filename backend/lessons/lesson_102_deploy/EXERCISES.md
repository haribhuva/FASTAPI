# Lesson 102: Exercises

## Easy: which kind of host?

A server, a platform, or a managed database beside a server?

1. You want to learn, and 20 friends will use it.
2. A club with 500 members. Nobody there knows Linux.
3. You know Linux, but you are afraid of losing the data.

## Medium: a check that is missing

`check_server.py` does not look at the cookie of the login. In `my_check.py`, write `cookie_problem(header: str) -> str | None`. It gets the text of a `Set-Cookie` header, and returns `None` if everything is good, and otherwise a sentence. Good means: `Secure` and `HttpOnly` are there, and `SameSite` is `lax` or `strict`. Capital and small letters do not matter.

Why did we leave this check out of our script?

## Hard: a watchman

In `my_watchman.py`, write `watch(ask: Callable[[], bool], tell: Callable[[str], None], rounds: int) -> None`. In each round, it asks once whether the website is well.

- After **three** failures one after another, it tells "down", and only once.
- When it is well again, it tells "up again".
- One single failure tells nothing. Why?
- `ask` may also raise an `OSError`. That is a failure, too.

(Leave the waiting between the rounds out. Whoever calls it can wait inside of `ask`.)

Where must this program run, and where not?

## For real

Follow [docs/DEPLOY.md](../../docs/DEPLOY.md). It costs a little money, and half a day. If you do not want to do this now, read it once from beginning to end, and write down each sentence that you do not understand.

## Quiz

1. What does "it works" not tell you?
2. Why do you run the check on your own computer, and not on the server?
3. Your firewall is closed, but strangers can reach Redis. How can that be?
4. The browser shows a lock. Name two things that can still be wrong.
5. Why do you make the first backup on the first day?
