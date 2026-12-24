# Lesson 24: Testing properly

After this lesson you can write tests that find mistakes, that do not disturb each other, and that give the same result every day.

## 1. The problem

The library charges a late fee: 5 cents a day, and never more than 100 cents. You change one line of the code. All tests are green. A week later, a member shows you a bill for 40 euros.

How can all tests be green when the program is wrong?

Easily. A test is a program too, and it can be wrong in its own way. A green test that would **never** turn red is worse than no test. It gives you a good feeling, and no protection.

## 2. First principles

A test asks one question: "if I do this, do I get that?" It has three parts:

1. **Prepare:** build the situation.
2. **Act:** do the one thing that you want to test.
3. **Check:** compare the result with an answer that you worked out **yourself**.

A good test has three properties:

| Property | It means |
|---|---|
| It can fail | If the code is wrong, the test turns red |
| It stands alone | It passes alone, and in any order |
| It is repeatable | It gives the same result today, tomorrow and on another computer |

**In the library:** a test is an inspector who visits the desk with a prepared question, and already knows the right answer.

**Where this picture stops being accurate:** a human inspector notices other strange things too. A test sees only what it checks.

## 3. Make it work

[library.py](library.py) is the small app of this lesson. This is its rule:

```python
def late_fee(due: date, today: date) -> int:
    """Return the fee in cents. It never grows above the highest fee."""
    days_late = (today - due).days
    if days_late <= 0:
        return 0
    return min(days_late * FEE_FOR_EACH_DAY, HIGHEST_FEE)
```

`date` comes from Python's `datetime`. One date minus another gives a length of time, and `.days` is its number of days. `min` gives the smaller of two values.

`today` is a **parameter**. The function does not look at the calendar itself. That makes it easy to test. From [step1_works.py](step1_works.py):

```python
DUE = date(2026, 3, 10)


def test_three_days_late_cost_fifteen_cents() -> None:
    today = date(2026, 3, 13)  # prepare

    fee = late_fee(DUE, today)  # act

    assert fee == 15  # check
```

### Look at the borders

Mistakes like to hide at **borders**, where a rule changes. Somebody writes `<` and means `<=`. So test both sides of each border. You do not need to write five functions for that:

```python
@pytest.mark.parametrize(
    ("today", "expected"),
    [
        (date(2026, 3, 9), 0),
        (date(2026, 3, 10), 0),
        (date(2026, 3, 11), 5),
        (date(2026, 3, 30), 100),
        (date(2026, 3, 31), 100),
    ],
)
def test_the_borders_of_the_rule(today: date, expected: int) -> None:
    assert late_fee(DUE, today) == expected
```

`parametrize` runs one test several times. First come the names of the parameters, and then a list with the values for each run. Here are the day before, the due day, and the day after. Then come the day on which
the fee reaches 100, and the day after that.

```bash
uv run pytest lessons/lesson_24_testing/step1_works.py
```

pytest reports `6 passed`: one test, and one that ran five times.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) has four tests. **All are green, and all are bad.** Read them, and look for the mistakes before you go on:

```python
def test_the_fee_is_a_number() -> None:
    assert late_fee(DUE, date(2026, 3, 13)) is not None


def test_the_fee_is_calculated() -> None:
    today = date(2026, 3, 13)
    assert late_fee(DUE, today) == (today - DUE).days * FEE_FOR_EACH_DAY


def test_lend_a_book() -> None:
    yesterday = date.today() - timedelta(days=1)
    client.put("/loans/7", params={"due": yesterday.isoformat()})


def test_the_book_is_late() -> None:
    assert client.get("/loans/7/fee").json() == {"cents": 5}
```

(`timedelta(days=1)` is a length of one day. `isoformat()` writes a date as text, such as `2026-03-13`.)

1. The first test **checks almost nothing**. `is not None` means only: there is some value. A fee of 9,000 would be green too.
2. The second **repeats the code**. If the price in the code is wrong, the test uses the same wrong price.
3. The third **checks nothing at all**.
4. The fourth **needs the third**, and it needs the real date.

Run the fourth alone. `-k` chooses tests by a part of their name:

```bash
uv run pytest lessons/lesson_24_testing/step2_breaks.py -k book_is_late
```

```text
E       AssertionError: assert {'detail': 'T... is not lent'} == {'cents': 5}
```

It fails, but the app is fine. The book was lent by **another test**. One day you will delete or move that other test, and then search for a mistake that does not exist.

### Do your tests notice a mistake?

There is an honest way to find out: **damage the code on purpose**, and look whether a test turns red. [try_mistakes.py](try_mistakes.py) does this four times, in a temporary copy. Your files are not
changed. You do not need to read the program. "Better tests" are those of the next section.

```bash
uv run python lessons/lesson_24_testing/try_mistakes.py
```

| Mistake in the app | The bad tests | The better tests |
|---|---|---|
| One free day too many | noticed | noticed |
| The highest fee is forgotten | **not noticed** | noticed |
| Six cents, not five | noticed | noticed |
| A missing loan is not checked | **not noticed** | noticed |

The bad tests missed two of four mistakes. The first of those two is the bill for 40 euros. They noticed the other two only because of the fourth test, the one that cannot run alone.

This idea has a name: **mutation testing**. There are tools for it. By hand, one damaged line is often enough.

## 5. Make it right

We need three things: an empty store for each test, a day that we choose, and tidying up afterwards. All of this is in [step3_better.py](step3_better.py).

### Choose the day and the store

The app asks for the day and for its store through dependencies, `get_today` and `get_store`. In lesson 15, `dependency_overrides` replaced a dependency in a test. We use it again. But now many tests need the same
preparation, so we write it once, as a **fixture**:

```python
@pytest.fixture
def clean_app() -> Iterator[None]:
    """Give the app a chosen day and an empty store, and tidy up afterwards."""
    store = LoanStore()

    def get_empty_store() -> LoanStore:
        return store

    app.dependency_overrides[get_today] = the_thirteenth
    app.dependency_overrides[get_store] = get_empty_store
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def client(clean_app: None) -> TestClient:
    return TestClient(app)
```

- A **fixture** is a function that prepares something for a test. A test asks for it by **naming it as a parameter**. That is the idea of `Depends`, but in pytest, the name alone is enough.
- `yield` splits the function, as in lesson 16. What stands before it runs before the test. What stands after it runs afterwards, **even if the test failed**.
- There is one difference from lesson 16. FastAPI raises an error of the route again **at the `yield` line**, so a dependency needs `finally`. pytest does not do that, so a fixture works without it.
- One fixture may use another one: `client` names `clean_app`.
- pytest makes the fixture **anew for each test**. So each test has an empty store.
- `get_empty_store` returns the same `store` for all requests of one test. If it made a new one each time, the app would forget the loan between two requests.

Now a test is short, and tells its whole story:

```python
def test_a_late_book_costs_five_cents_a_day(client: TestClient) -> None:
    client.put("/loans/7", params={"due": "2026-03-10"})
    assert client.get("/loans/7/fee").json() == {"cents": 15}
```

For this test, it is always 13 March 2026. The 15 was worked out by a person, and not by the code.

```mermaid
flowchart LR
    F["Fixture:<br/>empty store, chosen day"] --> T["One test"]
    T --> C["Tidy up"]
    C --> F2["Fixture again,<br/>for the next test"]
```

### A test that can wait

`TestClient` sends one request, and waits for the answer. Sometimes you want many requests at once, or your test itself must `await` something. Then the test must be `async def`, and `TestClient` is not made for
use inside such a test. We take an `AsyncClient`:

```python
@pytest.mark.anyio
async def test_many_visitors_at_once(clean_app: None) -> None:
    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://test") as web:
        await web.put("/loans/7", params={"due": "2026-03-10"})
        questions = [web.get("/loans/7/fee") for _ in range(20)]
        answers = await asyncio.gather(*questions)
    assert [answer.json() for answer in answers] == [{"cents": 15}] * 20
```

- `@pytest.mark.anyio` tells pytest to run the test in an event loop. Without it, pytest cannot run an `async def` test.
- `ASGITransport` hands each request directly to the app. There is no network and no server. `http://test` is an invented address, because every request needs one.
- `gather` runs all twenty questions together, as in lesson 13. `_` is a name for a value that we do not use.
- `[{"cents": 15}] * 20` is a list with this answer twenty times.

The fixture in [conftest.py](conftest.py) chooses the event loop, `asyncio`. pytest reads a file with this name by itself, and its fixtures work in the whole folder. You do not import them.

**Careful:** this client does not start the app's lifespan (lesson 18). `with TestClient(app) as client:` does.

```bash
uv run pytest lessons/lesson_24_testing/step3_better.py
```

It reports `7 passed`. You can run any of them alone.

## 6. Make it fast

Slow tests are run seldom, and then they do not help. [measure.py](measure.py) checks the fee in three ways:

```bash
uv run python -m lessons.lesson_24_testing.measure
```

(`-m` starts a file by its import name. Python then finds the folder `lessons`.)

On our computer (6 cores, 14 GB of memory, Python 3.14.4), one check took:

| Way | Time for one check |
|---|---|
| Call the function | 0.0025 ms |
| Ask through `TestClient`, two requests | 25.9 ms |
| Start a real server, and ask it | 1,607.7 ms |

So put a rule into a **plain function**, and test all its borders there. Then write a few tests through the API. They check that the parts are joined correctly: the address, the validation, the 404. Start a
real server only for what nothing else can show, such as the crash in lesson 23.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Overrides | The real part is not tested | When the real part is what you want to test |
| Many fixtures | A reader must search for the preparation | When only one test needs it. Then write it in the test |
| Async tests | More code, and harder to read | When `TestClient` is enough. It usually is |
| Testing everything | Each change of the code breaks many tests | For code that has no rule of its own |

**Test what the visitor sees**, and not how the code does it. Then you can rewrite the inside, and the tests still help you.

**When you find a mistake in your app,** first write a test that fails because of it. Then repair the code. The test turns green, and this mistake cannot come back unseen.

## What changed in the Smart Library

The tests in `app/` already tidied up after themselves, but only in one file. That fixture now lives in [app/conftest.py](../../app/conftest.py), so it works for **all** test files of the app. It says
`@pytest.fixture(autouse=True)`: each test uses it, even without naming it.

If you look into that file today, you will find something else. In lesson 31, the app moves to a database. From then on, every test gets a fresh database of its own, and there is nothing left to tidy up.

## Remember

- Prepare, act, check. Work out the right answer yourself.
- Test both sides of every border.
- Each test stands alone. The date and the store are chosen, not found.
- Damage the code once. If no test turns red, a test is missing.

Now try the [exercises](EXERCISES.md). Then do [Checkpoint B](../checkpoint_b/README.md). Build its task yourself before asking to see a solution.

## Sources and checks

- `reference/fastapi/docs/en/docs/advanced/testing-dependencies.md`, about overrides
- `reference/fastapi/docs/en/docs/advanced/async-tests.md`, about `anyio`, `AsyncClient` and the lifespan
- pytest's documentation about [fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html) and [parametrize](https://docs.pytest.org/en/stable/how-to/parametrize.html)
- The table of mistakes and the times came from real runs. A second run of [measure.py](measure.py) gave 0.0025, 25.5 and 1,604.5 ms.
- [test_lesson.py](test_lesson.py) checks the claims. You do not need to read it.
