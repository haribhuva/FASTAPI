# Lesson 89: Exercises

## Easy: which check finds it?

"Did it finish?", the shape, or the facts?

1. `{"kind": "novel", "from_age": 12, "keywo`
2. `from_age` is `-3`.
3. The card says "poems", but it is a cookbook.
4. The answer is: "I cannot help with that."
5. A keyword that is not in the text.

## Medium: a way out

A text says nothing about the age. But the shape wants a number, so the model invents one. In `my_card.py`, write a class `HonestCard`, in which `from_age` may also be `None`. Add a field `sure: bool`.

Write `for_shelf(card: HonestCard) -> str`. It returns `"children"` up to 12, `"adults"` from 13, and `"ask a person"` if the age is missing or the model is not sure.

## Hard: tell the model what was wrong

Our second try asks the same question again. In `my_repair.py`, write `ask_and_repair(prompt: Prompt, shape, model) -> BaseModel`. If the shape is wrong, the second prompt also contains the first answer, and one sentence about which fields were wrong (from `error.errors()`, only `loc` and `type`).

Test with a `FakeModel` what stands in the second prompt. What does this way cost more?

## Quiz

1. Why do we check an answer although the provider knows the schema?
2. Why are accepted wrong answers worse than crashes?
3. Why does the bill come before the check?
4. Why do we count in millionths, and not in dollars with a comma?
5. What is the cheapest question?
