# Lesson 87: Exercises

## Easy: what now?

What should the app do? Try again, say 503, or something else?

1. The provider says 429, "too many requests".
2. The provider says 401, "wrong key".
3. The answer has `stopped="too_long"`.
4. No sign of life for 20 seconds.
5. All 10 seats are taken.

## Medium: a second provider

In `my_echo.py`, write a class `EchoModel` that fits the protocol `Model`. It answers with the last message in capital letters. The method `answer` is enough here. `stream` comes in the next lesson.

Put it into a `CarefulModel` and ask it something. That works. Now call `.cost(1, 1)`. This calculates the price of one token in and one token out (more in lesson 89). Which line in `app/llm.py` complains, and why is that good?

## Hard: a replacement

In `my_backup.py`, write `class WithBackup` with `answer(prompt)`. It has two models. If the first one raises `AiNotReadyError`, it asks the second one.

Test it with two `FakeModel`s. Then think: what happens to the visitor's patience if both are slow? And should the visitor know who answered?

## Quiz

1. Why was the list of books slow, although it does not use the model?
2. Why does `acquire` have `blocking=False`?
3. Why did `lru_cache` make several models?
4. What does the fake prove, and what does it not prove?
5. Why must the key never be in the browser?
