# Lesson 88: Streaming AI answers

After this lesson the visitor sees the words as they come. And a stream that breaks says so.

## 1. The problem

A model writes a long answer. That takes ten seconds. For ten seconds, the visitor looks at an empty page. After four, they press the button again. Now two answers are on their way, and you pay for both.

But the model did not think for ten seconds and then say everything at once. It wrote word after word (lesson 84). We only kept them back.

## 2. First principles

In lesson 22, you learned **SSE**: the answer stays open, and we send one small event after another. That fits perfectly, because the model works piece by piece anyway.

But a stream has one strict rule: **the status leaves first**. After the 200, we cannot say 503 any more. With a model, a lot can still happen after that:

- the line breaks in the middle,
- the model refuses to go on,
- the visitor leaves.

So we need two agreements:

1. **Wait for the first piece before the status leaves.** Most problems show up before it: a wrong key, a spent budget, a model that is down.
2. **Every end has a name.** A stream that simply stops looks like a finished answer.

## 3. Make it work

```bash
uv run python -m lessons.lesson_88_streaming_ai.step1_works
```

```text
0.1 s: 'Dune'
0.2 s: ' plays'
...
1.2 s: ' found.'
1.2 s: the end. 16 tokens
```

`model.stream(prompt)` gives pieces of text. At the very end, it gives the whole `Reply`, with the number of tokens. Only then do we know the price.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) streams, but it hides its problems:

```python
except AiNotReadyError:
    return  # it looks exactly like the end of a good answer
```

If the model is down, the visitor gets **200 and an empty page**. If the line breaks after "Take two of these pills, but never", the visitor sees exactly this, and thinks that it is all. The test in [test_lesson.py](test_lesson.py) shows the first case.

## 5. Make it right

From [step3_better.py](step3_better.py). First the dependency. It runs **before** the answer begins:

```python
def first_pieces(question: str) -> Iterator[Pieces]:
    pieces = get_model().stream(make_prompt(question))
    first = next(pieces)  # an error here is still an honest 503

    def all_pieces() -> Pieces:
        yield first
        yield from pieces

    try:
        yield all_pieces()
    finally:
        pieces.close()  # the visitor may have left
```

Then the route:

```python
@app.get("/ask", response_class=EventSourceResponse)
def ask(pieces: Annotated[Pieces, Depends(first_pieces)]) -> Iterator[ServerSentEvent]:
    try:
        for piece in pieces:
            if isinstance(piece, Reply):
                yield ServerSentEvent(event="end", data={"stopped": piece.stopped})
            else:
                yield ServerSentEvent(event="piece", data=piece)
    except AiNotReadyError as error:
        yield ServerSentEvent(event="problem", data={"code": error.code})
```

In lesson 22, we only sent values. `ServerSentEvent` also gives each event a **name**. So the page can tell a piece of text from the end. FastAPI turns `data` into JSON.

The page can rely on this: **exactly one `end` or one `problem`**. If neither comes, the line has died, and the page should say that.

### When the visitor leaves

`pieces.close()` ends our generator. Inside of it is a `with`, and this closes the line to the provider. So the model stops writing.

```bash
uv run python -m lessons.lesson_88_streaming_ai.measure
```

```text
words written for nobody: 5 of 100
```

Without this, you would pay for 100 words that nobody reads.

### In our app: the draft and the checked answer

`POST /ask/stream` in [app/ask.py](../../app/ask.py) has one more problem. In lesson 92, we check at the end whether the answer names a real source. But then the words are already on the screen.

So the pieces are only a **draft**. The event `end` brings the whole, checked answer, and the page puts it in place of the draft:

```text
event: piece
data: {"text":"It is the only"}

event: end
data: {"answer":"...","found":true,"sources":[...]}
```

(The browser's `EventSource` can only send GET. For a POST, the page reads the stream with `fetch`.)

## 6. Make it fast

The pretend provider writes 100 words, one every 30 ms.

| | First byte | Last byte |
|---|---|---|
| Everything at once | 3.14 s | 3.14 s |
| Stream | 0.12 s | 3.07 s |

The whole answer is **not faster**. But the visitor sees after a tenth of a second that something is happening, and can already read.

## 7. Trade-offs

- With a stream, you show words that you have not checked yet. If that would be dangerous (medicine, law, children), do not stream. Check first, then show.
- A stream holds one of our ten seats until the last word, just like a normal answer. But if the visitor has a slow line, it can take longer.
- A proxy may collect the pieces and send them all together. Try it through your real front door (lesson 79).
- For answers with a shape (lesson 89), a stream helps little: half a JSON is no JSON.
- For a job in the background, nobody is watching. Then do not stream.

## What changed in the Smart Library

- `POST /ask/stream` sends the events `piece`, and then `end` or `problem`.
- Links are removed also inside a stream. [app/ai_text.py](../../app/ai_text.py) waits for whole words, because a link may be cut into two pieces (lesson 98).

## Remember

- A stream is not faster. It begins earlier.
- Take the first piece before you send the status.
- Every stream ends with `end` or `problem`.
- If the visitor leaves, stop the model.
- What was shown cannot be taken back. So call it a draft.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/tutorial/server-sent-events.md`
- [Claude: streaming](https://platform.claude.com/docs/en/build-with-claude/streaming)
- [test_lesson.py](test_lesson.py) and [app/test_ask.py](../../app/test_ask.py) check the claims, against the pretend provider.
