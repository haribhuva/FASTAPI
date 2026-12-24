# Lesson 19: Exercises

## Easy: does it freeze the others?

For each function, write "freezes" or "does not freeze". `slow_tool` is a normal function that needs a second.

```python
@app.get("/a")
def a() -> str:
    return slow_tool()


@app.get("/b")
async def b() -> str:
    return slow_tool()


@app.get("/c")
async def c() -> str:
    await asyncio.sleep(1)
    return "ready"


@app.get("/d")
async def d() -> str:
    await asyncio.sleep(0)
    return slow_tool()
```

(`asyncio.sleep(0)` gives the turn away once, without waiting.)

## Medium: repair a page

This page asks another server, and freezes everybody:

```python
from urllib.request import urlopen

from fastapi import FastAPI

app = FastAPI()


@app.get("/weather")
async def weather() -> dict[str, int]:
    with urlopen("http://127.0.0.1:8000/slow", timeout=5) as response:
        return {"size": len(response.read())}
```

Write two repaired versions in `my_weather.py`, in this folder: `/weather-1` with a normal `def`, and `/weather-2` with `run_in_threadpool`. Add a small page
`/quick` too, so that you can see whether the others are frozen.

To try them, start [step1_works.py](step1_works.py) on port 8000, and your own app in a second terminal with `--port 8001`.
This time you need both servers at once. Then use two tabs as in the lesson: first `/weather-1`, and at once `/quick`, both on port 8001. Which of your two versions is
better here, and why?

## Hard: find the freeze

Your colleague says: "`/quick` is sometimes slow. I measured it a hundred times, and the middle value is 3 ms. So everything is fine."

1. What is wrong with this conclusion?
2. Write down a plan of three steps to find the page that is guilty.
3. Try your plan on `step2_breaks.py`. Which exact words in the terminal give the answer?

## Quiz

1. Why can one `async def` function freeze all the others?
2. Why does a normal `def` not freeze them?
3. You see `result = slow_tool()` inside `async def`. What question do you ask?
4. What is wrong with `await run_in_threadpool(slow_tool())`?
5. When is `async def` the right choice?
