# Lesson 87: Solutions

## Easy

1. Try once more, after a short wait. Then 503.
2. No new try. 503 for the visitor, and a loud line in the log: a person must act.
3. No error. But do not treat it as complete. JSON that was cut off is useless.
4. Stop waiting. One more try, then 503.
5. 503 at once, with `Retry-After`.

## Medium

`my_echo.py`:

```python
from collections.abc import Iterator

from app.llm import Prompt, Reply


class EchoModel:
    name = "echo"

    def answer(self, prompt: Prompt) -> Reply:
        text = str(prompt.messages[-1]["content"]).upper()
        return Reply(text, tokens_in=prompt.size(), tokens_out=len(text) // 4 + 1)

    def stream(self, prompt: Prompt) -> Iterator[str | Reply]:
        reply = self.answer(prompt)
        yield reply.text
        yield reply
```

`answer` works. But `CarefulModel(EchoModel()).cost(1, 1)` raises a `KeyError`: there is no price for "echo" in `PRICES`. That is good. A model without a price would run without a budget (lesson 96), and you would see it only on the bill.

## Hard

`my_backup.py`:

```python
from app.errors import AiNotReadyError
from app.llm import Model, Prompt, Reply


class WithBackup:
    def __init__(self, first: Model, second: Model) -> None:
        self.first = first
        self.second = second

    def answer(self, prompt: Prompt) -> Reply:
        try:
            return self.first.answer(prompt)
        except AiNotReadyError:
            return self.second.answer(prompt)
```

`test_my_models.py`:

```python
import pytest

from app.errors import AiNotReadyError
from app.fake_llm import FakeModel
from app.llm import CarefulModel, Prompt
from lessons.lesson_87_calling_llm.my_backup import WithBackup
from lessons.lesson_87_calling_llm.my_echo import EchoModel

HELLO = Prompt("", [{"role": "user", "content": "Hello"}])


def test_the_echo_works_but_has_no_price() -> None:
    model = CarefulModel(EchoModel())
    assert model.answer(HELLO).text == "HELLO"
    with pytest.raises(KeyError):
        model.cost(1, 1)


def test_the_second_one_helps() -> None:
    down = FakeModel([AiNotReadyError("down")] * 2)
    model = WithBackup(down, FakeModel(["I am here"]))
    assert model.answer(HELLO).text == "I am here"
    with pytest.raises(AiNotReadyError):
        WithBackup(down, FakeModel([AiNotReadyError("down")])).answer(HELLO)
```

If both are slow, the waiting times add up. So you need one time limit for all of it together, as in lesson 74. And yes, the answer should say which model it was. Two models give answers of different quality, and you want to see that in your numbers.

## Quiz

1. All 40 threads were waiting for the model. The list needs a thread too.
2. Whoever waits for a seat holds a thread. Then the seats would help nobody.
3. It has no lock. All threads that came before the first model was ready made their own.
4. It proves that our code handles answers, errors and cuts. It says nothing about how good a real model answers.
5. Everybody can read what is in a browser. Then strangers ask on your bill.
