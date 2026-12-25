# Lesson 96: Long AI jobs, caching and budgets

After this lesson the AI in your app cannot spend more money in a day than you have decided.

## 1. The problem

A normal route costs almost nothing. A route with a model costs money, each time. That changes a lot:

- A bug in a loop asks a hundred thousand times over the weekend. On Monday, there is a bill.
- One member plays with it all day, and everybody else pays.
- Somebody attacks you. They do not need to break anything. They only ask, and ask.

OWASP calls this **Unbounded Consumption** (LLM06 in the list of 2026).

## 2. First principles

A parent gives a child money for a trip. "Look into your purse, and stop when it is empty" works, because there is only one child.

Now forty children have **one** common purse. All look inside at the same moment. All see 10 euros. All buy something for 2. You know this problem: it is the race of lesson 39.

A hotel does it another way. At the beginning, it blocks the **highest** amount on your card. When you leave, it takes the real price and gives back the rest. While the money is blocked, nobody else can spend it.

So there are three tools, and we use them in this order:

1. **Do not ask twice**: remember answers.
2. **Do not ask too often**: jobs that wait until it is worth it.
3. **A limit that holds**: put the money aside first.

## 3. Make it work: ask once

```bash
uv run python -m lessons.lesson_96_budgets.step1_works
```

```text
You said: Who wrote Dune?
You said: Who wrote Dune?
You said: Who wrote Emma?
the model was asked 2 times
```

In the app, `POST /ask` remembers each good answer in Redis for ten minutes (lesson 72). Two things are special:

- **The key holds everything that changes the answer**: the version of our rules, the name of the model, the embedder and the question. If you change the rules, you raise `VERSION`, and nobody sees old answers.
- **The question is not readable in Redis.** We save only its hash. People ask private things.

All members share these answers, because all of them read the same books. **Never** do this with `POST /assistant`. Its answer depends on who is asking, so Asha would see Ben's loans.

If you add a book, an old "answer" may live for ten more minutes. We accept that. We do not remember "I found nothing", so a new book helps at once.

## 4. Make it break: look first, pay later

From [step2_breaks.py](step2_breaks.py):

```python
if self.spent >= self.most:
    return False
reply = model.answer(prompt)  # this takes time. The bill is still empty
self.spent += model.cost(...)
```

```bash
uv run python -m lessons.lesson_96_budgets.step2_breaks
```

```text
allowed: 10 cents. 40 of 40 answered, spent 72 cents
```

Every one of them looked at an empty bill. The slower the model, the bigger the hole.

## 5. Make it right: put it aside first

We know the highest price before we ask: all tokens that we send, and `most_tokens` for the answer. From [app/ai_budget.py](../../app/ai_budget.py):

```python
aside = model.most_cost(prompt)
self.put_aside(member_id, aside)  # one UPDATE: only if it stays below the limit
...
self.correct(member_id, day, real - aside)
```

```bash
uv run python -m lessons.lesson_96_budgets.step3_better
```

```text
allowed: 10 cents. 4 of 40 answered, spent 7.2 cents
```

The limit holds. It is also a little strict: in the end, only 7 cents were spent, and still the fifth one was refused. At that moment, the highest price of the first four was put aside, about 8 cents. Another 2 did not fit. We prefer that to a hole.

There are two limits: one for each member, and one for **all** together. Members can make new accounts. So the first one alone does not protect you.

What happens at the end of a question?

| What happened | What is on the bill |
|---|---|
| A whole answer | The real price |
| No answer at all, such as "all seats are taken" or "too slow" | Nothing. After "too slow", the provider may still count something. This is one more reason for the limit at the provider |
| The stream broke off in the middle | The highest price. We do not know what the provider has counted |
| Our app crashed | The highest price, until tomorrow |

If the budget is spent, the answer is 429, with `Retry-After` until midnight (in UTC). `GET /me/ai-budget` shows a member how much is gone.

**And one more wall outside of your code:** set a limit at the provider, too. It also holds if your own code is wrong.

### Work that nobody waits for

The page of a book shows what readers think of it: `GET /books/{id}/reviews/summary`. A visitor cannot wait for that, and many see the same text. So it is a **job** (lesson 83).

But when? A new summary after each review would be a waste. After the 100th review, the 101st changes almost nothing. So we ask at 3 reviews, then at 6, 12, 24, and so on.

```python
if count < max(ENOUGH_REVIEWS, 2 * old.reviews if old else 0):
    return
```

One more trap: a job that fails is tried again. With a model, **each try costs money**. If the answer is unusable, or the budget is spent, our job does not fail. It writes a line into the log and waits for the next review. If the model is down, the job does fail, and is tried again later, at most 5 times (lesson 83). Then there was no answer, so mostly there is no price either.

## 6. Make it cheap

```bash
uv run python -m lessons.lesson_96_budgets.measure
```

| 200 reviews of one book | Asked the model | Price, Opus 5.6 |
|---|---|---|
| A new summary each time | 198 times | 183 cents |
| Only with twice as many | 7 times | 5 cents |

Two offers of the providers, which we do not use yet:

- **A cheaper queue.** Claude has "batches": you send many questions at once, and get the answers within 24 hours, often within one. They cost half. This is good for "sum up all old books".
- **A cache for prompts.** If many prompts begin with the **same** long text, the provider remembers this part, and it costs only a small share. For Opus 5.6, the text must have at least 512 tokens. Our rules are shorter, so for `POST /ask` it would bring nothing. In a long loop of an assistant (lesson 94), the common beginning grows with each round. There it can help.

## 7. Trade-offs

- A short memory shows new facts sooner. A long one saves more.
- A low limit stops good members. Look at the real numbers first, and then choose.
- Our budget writes two rows for each question, and the one for all is the same for everybody. So questions wait for each other here, for a very short time. Next to a model that needs seconds, this is nothing.
- "Twice as many" means that a new bad opinion may stay invisible for a long time. For a shop, take "or once a week".

## What changed in the Smart Library

- The table `ai_spending`: for each day, one row for each member, and one for all.
- `LIBRARY_AI_CENTS_PER_MEMBER=50` and `LIBRARY_AI_CENTS_FOR_ALL=500`.
- `GET /me/ai-budget`, and the error 429 `ai_budget_spent`.
- `GET /books/{book_id}/reviews/summary`, and the job behind it, in [app/summaries.py](../../app/summaries.py).
- `cache.get` and `cache.put` in [app/cache.py](../../app/cache.py).

## Remember

- With a model, each request has a price. So it needs a budget.
- Put the highest price aside first. Give back afterwards.
- One limit for each member, one for all, and one at the provider.
- Share an answer only if it does not depend on who is asking.
- A job that costs money must not try again for ever.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [OWASP Top 10 for LLM Applications 2026](https://genai.owasp.org/top-10-for-llm-applications-2026/), LLM06
- [Claude: batches](https://platform.claude.com/docs/en/build-with-claude/batch-processing) and [prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- [test_lesson.py](test_lesson.py) and [app/test_ai_budget.py](../../app/test_ai_budget.py) check the claims, with the pretend model and the real prices.
