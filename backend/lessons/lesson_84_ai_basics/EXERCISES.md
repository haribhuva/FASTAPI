# Lesson 84: Exercises

## Easy: model or program?

Would you take an AI model, or a normal program?

1. Is this review friendly or angry?
2. How many books has a member borrowed?
3. A member writes: "I liked Dune. What else could I read?"
4. Is this email address already in use?
5. Sum up 200 reviews in three sentences.

## Medium: a model that looks at two words

`NextWord` looks only at one word. In `my_model.py`, write `TwoWords` with the same methods `chances` and `write`. It looks at the last **two** words. (For the first word of a sentence, you need a sign for "beginning".)

Let both write 1,000 sentences. How many are invented now? And what is the disadvantage?

## Hard: search by meaning

In `my_search.py`, write `embed_text(text: str) -> dict[str, float]`. It adds up the embeddings of all words with more than 3 letters (use `embed(word, SENTENCES)` from `step3_better.py`). Then write `best(question: str) -> str`. It gives back the sentence from `SENTENCES` that is most similar.

Try `best("a sailor on his boat")` and `best("witch dragon")`. Then try a question with words that are in no sentence. What happens, and what should happen?

## Quiz

1. What is the difference between training and inference?
2. Why does a model sometimes invent things?
3. What is a token, and why does it matter for the bill?
4. What does a cosine similarity of 1 say?
5. How does a chat "remember" your first question?
