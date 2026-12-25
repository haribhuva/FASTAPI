# Lesson 89: Structured output, tokens and cost

After this lesson your code can work with the answer of a model, and you know what each answer costs.

## 1. The problem

A librarian adds a new book. The model should suggest a card: what kind of book, from which age, and a few keywords. These go into **fields**, so our code needs a number and a list. It cannot do anything with a friendly letter.

So you write: "Please answer only with JSON!" On Monday, it works. On Tuesday, the model answers: "Sure! Here is the card you asked for:"

## 2. First principles

You know this problem. In lesson 10, visitors sent us JSON, and we could not trust it. We described the shape with a Pydantic class, and everything else was refused.

**The answer of a model is input from outside, just like that of a visitor.** So it gets the same check.

There are three steps, and each one finds something else:

1. **Say the shape.** Most providers accept a **JSON Schema**, a description of the allowed JSON. Pydantic makes it out of our class. This is called **structured output**.
2. **Check the shape.** Never leave this out. The answer may be cut off or refused, and the shape is no longer complete.
3. **Check the facts.** The shape says that `from_age` is a number. It does not say that 12 is **right**.

## 3. Make it work

From [step1_works.py](step1_works.py):

```python
class BookCard(BaseModel):
    kind: Literal["novel", "children", "facts", "poems"]
    from_age: Annotated[int, Field(ge=0, le=18)]
    keywords: Annotated[list[str], Field(max_length=5)]


Prompt(RULES, messages, most_tokens=1_000, shape=BookCard)
```

```bash
uv run python -m lessons.lesson_89_structured.step1_works
```

```text
BookCard(kind='novel', from_age=12, keywords=['desert', 'spice'])
13 is a number, and not a text
```

`Literal` is the best friend of a model: it can choose only one of four words. Then your code needs only four cases.

## 4. Make it break

[library.py](library.py) has ten answers, one right and nine with typical mistakes. We wrote them ourselves, as examples. [step2_breaks.py](step2_breaks.py) hopes, and uses `json.loads`:

```bash
uv run python -m lessons.lesson_89_structured.step2_breaks
```

```text
accepted: {"kind": "science fiction", "from_age": 12, "keywords": ["desert"]}
accepted: {"kind": "novel", "from_age": "twelve", "keywords": ["desert"]}
accepted: {"kind": "novel", "from_age": 120, "keywords": ["desert"]}
accepted: {"kind": "novel", "age": 12, "keywords": ["desert"]}
accepted: {"kind": "novel", "from_age": 12, "keywords": "desert, spice"}
1 fine, 4 crashed, 5 wrong and nobody noticed
```

The four crashes are not the worst. You see them. The five others land in your database.

## 5. Make it right

From [app/llm.py](../../app/llm.py):

```python
def read_shape[T: BaseModel](reply: Reply, shape: type[T]) -> T:
    if reply.stopped != "finished":
        raise AiAnswerUnusableError(reply.stopped)
    try:
        return shape.model_validate_json(reply.text)
    except ValidationError as error:
        raise AiAnswerUnusableError(f"{error.error_count()} fields") from None
```

First `stopped`, then the shape. In [step3_better.py](step3_better.py), we allow one more try, and then we check the facts:

```python
card.keywords = [word for word in card.keywords if word.lower() in about.lower()]
```

A keyword that is not in the text may be invented, so we leave it out. Sometimes we lose a good one. This is a simple check. But for many things there is one: does this number exist in our table? Is this date in the future? Does the sum fit?

```bash
uv run python -m lessons.lesson_89_structured.step3_better
```

```text
10 of 10 are good, after 19 questions
keywords that the text really has: ['desert']
the bill: 1.81 cents
```

Nine answers were bad, so we asked again for these nine: 10 + 9 = 19 questions. (In our test, the second answer is always good. In real life, only most of them are.) If the second one is bad too, the visitor gets an honest 502, "no usable answer".

**Not everything belongs in a schema.** Some rules, such as "at most 5 keywords", are not understood by every provider. The package of Claude then writes them into the description of the field, as a wish. Our own check is the only place where **all** rules hold. So we never leave it out.

### The bill

You pay for each token. The reply says how many there were:

```python
bill.millionths += model.cost(reply.tokens_in, reply.tokens_out)
```

Three things to notice:

- **The bill comes before the check.** An answer that we throw away costs just as much.
- **We count in millionths of a dollar, in whole numbers.** Never use `float` for money: `0.1 + 0.2` is not exactly `0.3`. And it is practical: $4 for a million tokens is just 4 for one. (This works for the prices in our app. Claude Haiku costs only 0.1 millionths for a token that we send. For such a model, count in a smaller unit, such as ten-millionths.)
- **The written tokens are more expensive** than the ones we send, here five times.

## 6. Make it cheap

[measure.py](measure.py) takes our real prompt with four sources, and 100 tokens for the answer:

```bash
uv run python -m lessons.lesson_89_structured.measure
```

| Model | Price for a million tokens, in / out | 1,000 questions |
|---|---|---|
| Claude Opus 5.6 | $4 / $20 | $3.51 |
| Claude Sonnet 5.6 | $2 / $10 | $1.76 |
| Claude Haiku 5.5 | $0.10 / $0.50 | $0.09 |

(Prices of December 2026. Look them up before you decide. Large models also "think" before they answer, and these tokens are on the bill as written ones. So the real number is higher.)

What makes it cheaper, from the best to the smallest:

1. **Do not ask.** Without a source, we do not ask the model at all (lesson 92).
2. **Ask once.** Remember answers (lesson 96).
3. **A smaller model**, if your test questions say that it is good enough (lesson 99).
4. **Send less.** Four short passages, and not twenty whole books.
5. **Write less.** "At most 120 words."

## 7. Trade-offs

- A shape helps your **code**. For a person who reads, normal text is often better.
- A very strict shape may force a model to invent something. Give it a way out: a field that may be empty, or the word "unknown".
- More tries mean more money and more waiting. Two are enough.
- A shape does not make an answer true.

## What changed in the Smart Library

- `Prompt` can carry a `shape`, and `read_shape` checks the answer.
- `PRICES` and `CarefulModel.cost`. A model without a known price stops the app when it starts.
- The summary of the reviews (lesson 96) is an answer with a shape: `mood`, `liked` and `disliked`.
- The metrics count tokens in both directions: `library_ai_tokens_total`.

## Remember

- The answer of a model is input from outside. Check it like the one of a visitor.
- First: did it finish? Then: the shape. Then: the facts.
- `Literal` leaves the model only a few choices.
- Bad answers cost money too.
- Money is counted in whole numbers.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [Claude: structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) and [pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- `reference/fastapi/docs/en/docs/tutorial/body-fields.md` for `Field`
- [test_lesson.py](test_lesson.py) checks the claims. The ten answers are our own examples, and no statistics about a real model.
