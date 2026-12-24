# Lesson 19: Solutions

## Easy

- `a` does not freeze the others. FastAPI runs it in a helper thread.
- `b` freezes them.
- `c` does not freeze them. It gives the turn back while it waits.
- `d` freezes them. One `await` does not help. `slow_tool()` still keeps the turn for a second.

## Medium

```python
from urllib.request import urlopen

from fastapi import FastAPI
from fastapi.concurrency import run_in_threadpool

app = FastAPI()


def ask_weather() -> int:
    with urlopen("http://127.0.0.1:8000/slow", timeout=5) as response:
        return len(response.read())


@app.get("/weather-1")
def weather_1() -> dict[str, int]:
    return {"size": ask_weather()}


@app.get("/weather-2")
async def weather_2() -> dict[str, int]:
    return {"size": await run_in_threadpool(ask_weather)}


@app.get("/quick")
async def quick() -> dict[str, str]:
    return {"message": "Here you are"}
```

```bash
uv run uvicorn lessons.lesson_19_blocking.my_weather:app --port 8001
```

Both answer `{"size":21}` after two seconds, and `/quick` never waits. The first is better here: it is simpler, and there is nothing else to `await`.

## Hard

1. The middle value hides the slowest answers. In our measurement, the middle was 2.5 ms, and one visitor still waited 1.8 seconds. Ask for the longest
   time too.
2. For example: first, look for the times when `/quick` was slow, and for the other pages that were visited at the same moment. Second, start the app
   with `PYTHONASYNCIODEBUG=1`, and visit those pages. Third, look in the guilty function for a call that takes time and has no `await`.
3. The line that begins with `Executing` and ends with `took`, and a number of seconds. The line Uvicorn writes for the request, `GET /slow`, stands
   directly above it.

## Quiz

1. They share one event loop, and it cannot interrupt a job.
2. FastAPI runs it in a helper thread, and the event loop stays free.
3. "Does this take time?" If it does, it blocks, because there is no `await`.
4. The brackets call the tool at once, in the event loop, so everybody freezes. Then it fails, because the answer of the tool is not a function. Hand over the function without brackets.
5. When you use `await` inside, and nothing inside blocks.
