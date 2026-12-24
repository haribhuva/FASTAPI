# Lesson 14: Solutions

## Easy

1. Pydantic
2. Uvicorn
3. Starlette
4. Your own function
5. Uvicorn

## Medium

1. All six steps, with status 201.
2. Steps 1, 2, 3, 5 and 6, with status 422. The title is good, so step 3 appears. The pages are wrong, so step 4 does not.
3. Steps 1, 2, 5 and 6, with status 422. The JSON itself is broken. FastAPI notices this before Pydantic, so there is no
   title to check.

For `/boks`: steps 1, 5 and 6, with status 404. Starlette found no function, so nobody even asked for a body.


## Hard

```python
import json


async def app(scope, receive, send) -> None:
    if scope["type"] != "http":
        return

    if scope["path"] != "/hello":
        status, answer = 404, {"detail": "Not found"}
    elif scope["method"] != "GET":
        status, answer = 405, {"detail": "Method not allowed"}
    else:
        status, answer = 200, {"message": "Welcome"}

    await send(
        {
            "type": "http.response.start",
            "status": status,
            "headers": [(b"content-type", b"application/json")],
        }
    )
    await send({"type": "http.response.body", "body": json.dumps(answer).encode()})
```

`elif` means "otherwise, if". Python tries the conditions from the top, and takes the first one that is true. `status, answer = 404, {...}`
fills two names in one line.

FastAPI finds the function for a path and a method, turns the answer into JSON with the right headers, and makes `/docs`. It also checks
the input, which this small app does not need.

## Quiz

1. No. It is an agreement about how a server and an app talk.
2. The facts about the request, a function that gives the next piece of the body, and a function that sends the answer.
3. It read only the first piece. A small body fits in one piece.
4. No. The input was refused first. (If you raise a 422 yourself, as in lesson 9, then your function did run.)
5. A normal `def` cannot give the turn back. In the event loop, it could freeze every other visitor.
