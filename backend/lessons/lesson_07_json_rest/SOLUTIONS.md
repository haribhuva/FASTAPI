# Lesson 7: Solutions

## Easy

1. `200`
2. `201`. Something new was created.
3. `401`. We do not know who they are.
4. `403`. We know who they are, and they may not do this.
5. `422`. The JSON can be read, but the value breaks our rules.
6. `500`. The problem is ours.
7. `409`. The request was fine, but it clashes with how things are now.

## Medium

| Method | Address | Good result |
|---|---|---|
| `GET` | `/books/7/reviews` | 200 |
| `POST` | `/books/7/reviews` | 201 |
| `PATCH` | `/reviews/31` | 200 |
| `DELETE` | `/reviews/31` | 204 |

You may also have written `/books/7/reviews/31`. That is a fair choice too. The short form
works because each review has its own number.

`GET /deleteReview/31` breaks a promise. `GET` should only read. Browsers and search engines
follow `GET` links freely, so one of them could delete reviews just by visiting. It also puts
the action in the address.

## Hard

```python
import json


def read_book(text: str) -> tuple[int, dict[str, object]]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return 400, {"detail": "This is not valid JSON"}
    if not isinstance(data, dict):
        return 422, {"detail": "Send one book, with labels"}
    if "title" not in data:
        return 422, {"detail": "The title is missing"}
    return 200, data


examples = ['{"title": "Emma"}', "{title: Emma}", '{"copies": 2}', '["Emma"]']
for example in examples:
    print(example, "->", read_book(example))
```

```text
{"title": "Emma"} -> (200, {'title': 'Emma'})
{title: Emma} -> (400, {'detail': 'This is not valid JSON'})
{"copies": 2} -> (422, {'detail': 'The title is missing'})
["Emma"] -> (422, {'detail': 'Send one book, with labels'})
```

In the type hint, `object` means "any kind of value".

`["Emma"]` is a list, not a dictionary. Without the `isinstance` check, the program would say
"The title is missing". That is true, but it does not help the sender. If a program went on to
use `data["title"]` on a list, it would crash.

These are three separate questions. Can I read it? Is it the right shape? Are the facts there?
In lesson 10, Pydantic asks all of them for us. It uses `422` for text that is not JSON as
well, so do not be surprised by that difference.

## Quiz

1. A dictionary is a value inside a running Python program. JSON is text that any language can
   read.
2. The kind of result: 2 for success, 3 for "look elsewhere", 4 for a problem in the request,
   and 5 for a problem in the server.
3. 401 means that we do not know who you are. 403 means that we know, and the answer is no.
4. The address names the thing, and the method names the action. So one address works with many
   methods, and clients can guess it.
5. `POST`. It may create something each time. `GET` only reads.
