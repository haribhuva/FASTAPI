# Lesson 84: Models, tokens, embeddings, context

After this lesson you can explain what an AI model does, without any magic. You build two tiny ones by hand.

## 1. The problem

The library should answer questions: "Do you have something about ships?" Everybody says: "Take AI for that."

But whoever believes in magic makes expensive mistakes. They trust an answer because it sounds good. They wonder why the bill grows. They do not know why the assistant has forgotten what they said an hour ago.

So first: what happens inside?

## 2. First principles

A normal program follows rules that a person wrote. For many things, nobody can write the rules. What makes a sentence sound right?

So we turn it around. We show the computer many examples, and it adjusts **numbers** until its guesses fit. The result is a **model**: a large table of numbers, and a way to calculate with it.

- **Training** is the time when the numbers are adjusted. It happens before, and only once.
- **Inference** is using the finished model. The numbers do not change any more. So the model learns nothing from your question.

A **large language model** (**LLM**) has read a huge amount of text. It has practised one single thing: **which piece of text comes next?**

## 3. Make it work

[step1_works.py](step1_works.py) is a language model with 18 sentences instead of the internet. It counts which word follows which.

```bash
uv run python -m lessons.lesson_84_ai_basics.step1_works
```

```text
after 'casts': {'a': 1.0}
after 'in': {'the': 1.0}
after 'the': {'sea': 0.08, 'ocean': 0.08, 'garden': 0.08, 'kitchen': 0.08}
it writes: the wizard casts a storm breaks the sea
```

To write a sentence, it chooses a likely next word. Then the next one. And so on.

The choice has some chance in it (the **dice** in the code). So a model may give two different answers to the same question.

A real LLM does the same loop. But it looks at everything that stands before, and not only at one word. And its numbers are not simple counts: there are billions of them.

## 4. Make it break

```bash
uv run python -m lessons.lesson_84_ai_basics.step2_breaks
```

```text
994 of 1000 sentences are in no book. For example:
 - the baker bakes bread in the sea
 - the baker eats bread in the city
 - the cook bakes cake in the house
 - the cook bakes cake in the ocean
```

Each step was likely. The whole is nonsense, but it **sounds** like a real sentence.

When an LLM states something false in a confident voice, people call it a **hallucination**. It is not a defect that somebody forgot to repair. The model always does the same: it writes what is likely. Often this is also true. It does not know the difference itself.

Large models are right much more often than our toy. But remember this for all of Part F: **a good sentence is no proof.**

## 5. Make it right: understand the parts

### Tokens: the pieces

A model does not see letters or words. It sees **tokens**: pieces of text that come often. [step3_better.py](step3_better.py) finds them as real models do. It begins with single letters. Again and again, it joins the pair that comes most often.

```bash
uv run python -m lessons.lesson_84_ai_basics.step3_better
```

```text
'the captain': 6 tokens ['the ', 'ca', 'p', 't', 'ai', 'n']
'the captains': 7 tokens ['the ', 'ca', 'p', 't', 'ai', 'n', 's']
'der Kapitän': 10 tokens ['d', 'e', 'r', ' ', 'K', 'a', 'p', 'it', 'ä', 'n']
```

What is frequent becomes one piece. What is rare falls apart into many. So if the model has read only little text in a language, a text in that language needs more tokens.

Why does this matter to you? **You pay for each token, and you wait for each token.** As a rough rule, a token of English text has about 4 letters. For the exact number, ask the provider.

### Embeddings: meaning as numbers

How can a computer know that a wizard is more like a witch than like soup?

Look at the **neighbours**. Words that are used in the same way have similar neighbours. So we describe each word by its neighbours. We look at two words to the left and two to the right. We leave out short words such as "the" and "a", because they stand beside everything:

```text
wizard: {'casts': 1, 'fights': 1}
witch:  {'casts': 1, 'fights': 1}
wizard and witch: 1.00
captain and sailor: 1.00
wizard and soup: 0.00
```

Nobody told the computer that a witch is something like a wizard. It follows from the sentences.

A list of numbers that describes a meaning is called an **embedding**. Real ones have a few hundred numbers, for words and also for whole texts. A model has learned them.

To compare two of them, we take the **cosine similarity**. Imagine each list as an arrow. If two arrows point in the same direction, it is 1. If they have nothing in common, it is 0.

**In the library:** books about similar things stand close together on the shelf. An embedding is the place on the shelf. But this shelf has not one direction, it has hundreds.

**Where this picture stops being accurate:** a librarian can tell you why a book stands there. With an embedding, nobody can say what the 17th number means.

### Context: all that the model sees

The model remembers **nothing** between two requests. What it should know must be in the request: your rules, the question, and the whole talk so far. This is called the **context**. The **context window** says how many tokens fit in.

So how does a chat remember what you said before? The program sends everything again, each time.

## 6. What does it cost?

[measure.py](measure.py) calculates it. Each question has 50 tokens, and each answer 200. We take $4 for a million tokens that we send, and $20 for a million that the model writes. (This is the price of Claude Opus 5.6 in December 2026. Prices change.)

```bash
uv run python -m lessons.lesson_84_ai_basics.measure
```

| Questions in one talk | Tokens sent | Price |
|---|---|---|
| 1 | 50 | 0.42 cents |
| 10 | 11,750 | 8.70 cents |
| 20 | 48,500 | 27.40 cents |
| 40 | 197,000 | 94.80 cents |

Twice as many questions, but four times as many tokens sent. So a long talk needs an end, or a summary of the old part.

## 7. Trade-offs

| Good for a model | Better a normal program |
|---|---|
| Understanding free text | Counting, calculating, sorting |
| Summing up, rewriting | "How many copies are there?" Ask the database |
| Finding things by meaning | Finding an exact number or name |
| Somebody checks the result | An error would be dangerous, and nobody checks |

First ask: could an `if` or an SQL question do it? Then it is faster, cheaper, and right each time.

## What changed in the Smart Library

Nothing yet. But the package `numpy` came for the next lessons. It calculates quickly with large tables of numbers.

## Remember

- A model is a table of numbers that was adjusted with examples.
- An LLM writes what is likely. That is often true, but not always.
- You pay for tokens: the ones you send, and the ones it writes.
- An embedding is a meaning as a list of numbers. Similar meaning, similar direction.
- The model remembers nothing. You send the context each time.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [Claude: context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows) and [pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- [Sennrich and others: how rare words are cut into pieces](https://arxiv.org/abs/1508.07909), the idea behind our tokens
- Our models are toys. They show the idea, and not the quality of real ones.
- [test_lesson.py](test_lesson.py) checks the claims.
