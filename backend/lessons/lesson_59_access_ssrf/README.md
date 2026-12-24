# Lesson 59: A01 Broken Access Control, with SSRF

After this lesson you can find a forgotten door, and stop your own server from being sent to forbidden places.

> Demonstrate this only against your own local app. Attacking other people's systems is a crime.

Lessons 59 to 68 follow the **OWASP Top 10** of 2025. This is a list of the ten most important groups of security risks in web apps. OWASP is a non-profit organization. Each lesson has a story, a weak version, a test that attacks it, and a checklist.

## 1. The problem

Last week, a colleague added `/members/export`, for a table in the office. It was urgent. The page works, and all tests are green.

On Monday, somebody publishes the email addresses of all members. The route never asked who was there.

The second story is stranger. Members may send the address of a picture for a book, and our server fetches it. Asha sends an address that begins with `http://127.0.0.1`. The "picture" is a secret report from **inside**.

## 2. First principles

**Broken access control** is number 1 of the list. It means: somebody can do what they should not. You know the three questions already:

1. Who are you? (lesson 54)
2. May you use this route? (lesson 57)
3. Is this yours? (lesson 58)

New here is **how such a mistake happens**. Nobody decides to leave a door open. Somebody just forgets one. So the question is: what happens **if we forget**?

- *Open by default*: a forgotten rule is an open door.
- *Closed by default*: a forgotten rule is a closed door. Somebody complains, and we repair it.

The second story is called **SSRF** (server-side request forgery). The attacker cannot reach the inner server. But **our** server can. So the attacker gives our server the address, and it goes there for them.

```mermaid
flowchart LR
    E[Attacker] -- blocked --x I[Inner server]
    E -- "please fetch this picture" --> L[Our app]
    L -- allowed --> I
```

**In the library:** the cellar is closed to visitors. But there is a friendly messenger. "Please bring me the paper that lies on the table in the cellar." The messenger has a key, goes down, and brings it.

**Where this picture stops being accurate:** a messenger would look at the paper, and wonder. A program carries everything.

## 3. Make it work

[step1_works.py](step1_works.py) fetches a picture from a pretended website. So the lesson needs no internet.

```bash
uv run python -m lessons.lesson_59_access_ssrf.step1_works
```

```text
b'(a picture)'
```

## 4. Make it break

[step2_breaks.py](step2_breaks.py) has both mistakes:

```python
@app.get("/members/export")
def export_members() -> str:  # The mistake: nobody asks who is there.

@app.post("/covers")
def add_cover(address: str, name: Annotated[str, Depends(get_name)]) -> str:
    return fetch(address)...  # The mistake: any address.
```

```bash
uv run python -m lessons.lesson_59_access_ssrf.step2_breaks
```

```text
export without a login: "asha@example.com, ben@example.com"
a 'picture' for Asha:  "inner report: the key of the safe is 4711"
```

The inner server is a real one. It runs on your computer for a moment, and trusts everybody who can reach it. Many inner servers do that. In a cloud, the address `169.254.169.254` is famous: there, a server can ask for its own secret keys.

Now the **attacker's tests**. The variable `TRY` chooses the version that they attack:

```bash
TRY=step2_breaks uv run pytest lessons/lesson_59_access_ssrf
```

```text
2 failed, 17 passed
```

Good: the tests really find the holes. Write such a test **before** you repair something. Otherwise you do not know whether it can find anything.

## 5. Make it right

### One lock for the whole office

From [step3_better.py](step3_better.py):

```python
# Everything in this router is only for librarians, also what we add next year.
office = APIRouter(prefix="/members", dependencies=[Depends(get_librarian)])
```

Whoever adds a route to `office` gets the lock for free. They cannot forget it. (They could still write a route outside of `office`. The test of all routes finds that.)

### Known places only

For the messenger, we do not write a list of **forbidden** addresses. There are too many ways to write one and the same address. We write a list of **allowed** ones:

```python
known = parts.scheme == "https" and parts.hostname in PICTURE_HOSTS
if not known or port is not None or parts.username is not None:
    raise ForbiddenAddressError(address)
found = [ipaddress.ip_address(place) for place in find(parts.hostname)]
if not found or not all(place.is_global for place in found):
    raise ForbiddenAddressError(address)
```

- `urlsplit` takes the address apart. We compare the **whole** name of the host. `https://covers.example@evil.example/` looks good, but everything before the `@` is only a user name.
- `find` asks the **DNS**, the telephone book of the internet: which number belongs to this name? Even a known name must not lead to an inner number. `is_global` is false for the numbers of inner networks and of this computer itself.
- `follow_redirects=False`. An allowed website could answer: "the picture is now at `http://127.0.0.1`". We do not follow.
- `timeout=5`, `LONGEST_VISIT` and `MOST_BYTES`: the other server decides neither how long we wait, nor how much we read. `timeout=5` counts only each **silence**. A server that sends one letter every second could keep us for weeks. So we also look at the clock ourselves.

```bash
uv run python -m lessons.lesson_59_access_ssrf.step3_better
uv run pytest lessons/lesson_59_access_ssrf
```

```text
export without a login: 401
a 'picture' for Asha:  422 {"detail":"We cannot use this address"}
a real picture: b'(a picture)'
...
19 passed
```

**One gap is left.** We ask the telephone book, and a moment later the client asks it **again**. In between, the owner of the name can change the number. Because we only allow hosts that we trust, this is a small risk. If you must allow **every** host, a check like ours is not enough. Then the server that fetches needs a network from which it cannot reach the inside at all.

## 6. Make it fast

We do not measure here. The check asks the DNS once more, and then a request goes through the internet. Compared with that, comparing some texts costs nothing you could notice.

But think of the threads (lesson 20): while our app waits for a slow website, a thread is occupied. That is one more reason for `timeout=5`.

## 7. Trade-offs

| Way | Good | Bad |
|---|---|---|
| Visitors send the picture itself (lesson 21) | No SSRF possible | Work for the visitor |
| Fetch only from known hosts | Simple and strong | The list needs care |
| Fetch from everywhere | Comfortable | Needs a separate network, and much care |

The best protection is often to **not** build the messenger.

## What changed in the Smart Library

Nothing. We looked, and it holds:

- The app never fetches an address that a visitor sends.
- [app/test_permissions.py](../../app/test_permissions.py) compares **all** routes in `/docs` with a list. A forgotten rule makes this test fail (lesson 57).

## Checklist

- [ ] Every route has a rule, or stands in a short list of open ones.
- [ ] A test compares this list with the real routes.
- [ ] Groups of routes have one common lock.
- [ ] Tests try each route without a login, as another member, and with a foreign number.
- [ ] The server fetches only from known hosts, over HTTPS, without redirects, with limits.

## Remember

- Ask: what happens if we **forget** the rule? It should be a closed door.
- SSRF: the attacker borrows the legs of your server.
- Write a list of what is allowed, and not of what is forbidden.
- First see the security test fail. Then repair.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [OWASP Top 10:2025, A01 Broken Access Control](https://owasp.org/Top10/2025/A01_2025-Broken_Access_Control/). SSRF (CWE-918) is one of the weaknesses in this group.
- [OWASP API Security: Server Side Request Forgery](https://owasp.org/API-Security/editions/2023/en/0xa7-server-side-request-forgery/)
- [Python: ipaddress](https://docs.python.org/3/library/ipaddress.html)
- [test_lesson.py](test_lesson.py) checks the claims.
