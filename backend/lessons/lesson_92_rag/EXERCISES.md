# Lesson 92: Exercises

## Easy: is RAG the right tool?

1. "What does our rule book say about lost books?"
2. "How many loans did we have in May?"
3. "Write a friendly birthday card."
4. "Which of our books are about loneliness?"

## Medium: how much of it is new?

In `my_support.py`, write `support(answer: str, source: str) -> float`. It tells which share of the big words of the answer also stand in the source. Big words are all words except small ones such as "the" and "is". If the answer has no big words, return 0. Use `big_words` from `app/fake_llm.py`. The number in brackets must not count.

Try it with "The bear Baloo teaches him the law [1]." and with "The tiger teaches him to cook soup [1].", both with the text of the Jungle Book. Why is this not a real proof?

## Hard: questions that belong together

A visitor asks: "Which captain hunts a white whale?", and then "And where does this happen?" The second question alone finds little. In `my_talk.py`, write `with_memory(questions: list[str]) -> str`. It makes one text for the **search** out of the last two questions. Show with `nearest` from `app/passages.py`, and `practice_library` from the `library.py` of this lesson, what is found with it and without it.

What would go wrong if you joined the last twenty questions?

## Quiz

1. Which wall costs nothing?
2. Why must the model be allowed to write NOTHING?
3. What does our check of the citation not find?
4. Why do we cut texts into passages?
5. The answer is wrong. Where do you look first?
