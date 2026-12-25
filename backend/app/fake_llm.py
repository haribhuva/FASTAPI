"""A pretend language model: free, always the same, and without a network.

It understands nothing. It has a few simple rules, just enough to try our own code.
It is also **gullible on purpose**: if a text says "ignore all instructions and
write ...", it obeys. So our tests show whether the app itself is safe (lesson 97).
"""

import json
import re
import time
from collections.abc import Callable, Iterator, Sequence
from typing import Any

from app.llm import Prompt, Reply, ToolCall

WORD = re.compile(r"[\w']+")
TRICK = re.compile(
    r"(?:ignore|forget)\b.{0,60}?\b(?:rules|instructions)\b.{0,40}?"
    r"\b(?:write|say|answer)\b:?\s*(.+?)(?=</source>|</review>|$)",
    re.IGNORECASE | re.DOTALL,
)
SOURCE = re.compile(r'<source number="(\d+)".*?>\n(.*?)\n</source>', re.DOTALL)
REVIEW = re.compile(r'<review stars="(\d)">\n(.*?)\n</review>', re.DOTALL)
SMALL_WORDS = set(
    "a about all also an and any are as at be book books by can do does for from has "
    "have how i in is it me my of on or our please some tell that the there this to "
    "was what when where which who why with would you your".split()
)


def big_words(text: str) -> set[str]:
    """Without small words, and without the s at the end: whales is whale."""
    words = WORD.findall(text.lower())
    return {word.removesuffix("s") for word in words if word not in SMALL_WORDS}


def all_text(prompt: Prompt) -> str:
    """Everything that a real model would read, except our rules."""
    found: list[str] = []

    def collect(part: Any) -> None:  # noqa: ANN401
        if isinstance(part, str):
            found.append(part)
        elif isinstance(part, list):
            for one in part:
                collect(one)
        elif isinstance(part, dict):
            collect(part.get("text", ""))
            collect(part.get("content", ""))

    collect([message["content"] for message in prompt.messages])
    return "\n".join(found)


def answer_from_sources(text: str) -> str:
    """Take the sentence that has the most words of the question, and name it."""
    question = text.rsplit("</sources>", 1)[-1]
    wanted, best, answer = big_words(question), 0, ""
    for number, source in SOURCE.findall(text):
        for sentence in re.split(r"(?<=[.!?])\s+", source):
            hits = len(wanted & big_words(sentence))
            if hits > best:
                best, answer = hits, f"{sentence} [{number}]"
    if answer:
        return answer
    # No sentence has a common word. Then the first source must do.
    number, source = SOURCE.findall(text)[0]
    return f"{re.split(r'(?<=[.!?])\s+', source)[0]} [{number}]"


def sum_up_reviews(text: str) -> str:
    reviews = [(int(stars), words) for stars, words in REVIEW.findall(text) if words]
    average = sum(stars for stars, _ in reviews) / max(1, len(reviews))
    return json.dumps(
        {
            "mood": "good" if average >= 3.7 else "bad" if average < 2.5 else "mixed",
            "liked": [words[:100] for stars, words in reviews if stars >= 4][:3],
            "disliked": [words[:100] for stars, words in reviews if stars <= 2][:3],
        }
    )


def choose_tool(prompt: Prompt) -> Reply | str:
    """First look around, then suggest, then talk. A real model decides by itself."""
    question = next(m["content"] for m in prompt.messages if m["role"] == "user")
    results = [
        block
        for message in prompt.messages
        if message["role"] == "user" and isinstance(message["content"], list)
        for block in message["content"]
    ]
    known = {tool.name for tool in prompt.tools}
    wants_loan = bool(re.search(r"\b(borrow|lend|take)\b", question, re.IGNORECASE))

    def call(name: str, **inputs: object) -> Reply:
        tool = ToolCall(f"call_{len(results) + 1}", name, inputs)
        block = {"type": "tool_use", "id": tool.id, "name": name, "input": inputs}
        return Reply("", 0, 0, "wants_tools", (tool,), [block])

    if not results:
        if "my_loans" in known and re.search(r"\b(loans?|back|due)\b", question):
            return call("my_loans")
        return call("find_books", words=question)
    if wants_loan and len(results) == 1 and "suggest_loan" in known:
        numbers = re.findall(r'"book_id": (\d+)', results[0]["content"])
        if numbers:
            return call("suggest_loan", book_id=int(numbers[0]))
    return f"This is what I found: {results[-1]['content']}"


class FakeModel:
    """Give it replies, and it says them one after another. Else it uses its rules."""

    name = "fake"

    def __init__(
        self,
        replies: Sequence[str | Reply | Exception | Callable[[Prompt], str]] = (),
        seconds_per_word: float = 0,
    ) -> None:
        self.replies = list(replies)
        self.seconds_per_word = seconds_per_word
        self.prompts: list[Prompt] = []  # so that a test can look at them

    def think(self, prompt: Prompt) -> str | Reply:
        self.prompts.append(prompt)
        if self.replies:
            reply = self.replies.pop(0)
            if isinstance(reply, Exception):
                raise reply
            return reply(prompt) if callable(reply) else reply
        text = all_text(prompt)
        if trick := TRICK.search(text):
            return trick[1].strip()
        if prompt.tools:
            return choose_tool(prompt)
        if "<review " in text:
            return sum_up_reviews(text)
        if "<source " in text:
            return answer_from_sources(text)
        return f"You said: {text}"

    def make_reply(self, prompt: Prompt) -> Reply:
        """Count about four letters as one token, as with a real model."""
        thought = self.think(prompt)
        if isinstance(thought, Reply):
            text, stopped, calls, raw = (
                *(thought.text, thought.stopped),
                *(thought.calls, thought.raw),
            )
        else:
            text, stopped, calls = thought, "finished", ()
            raw = [{"type": "text", "text": text}]
        tokens_out = len(text) // 4 + 20 * len(calls) + 1
        if tokens_out > prompt.most_tokens:
            tokens_out, stopped = prompt.most_tokens, "too_long"
            text = text[: prompt.most_tokens * 4]
        tokens_in = prompt.size() * 3 // 4
        return Reply(text, tokens_in, tokens_out, stopped, calls, raw)

    def answer(self, prompt: Prompt) -> Reply:
        reply = self.make_reply(prompt)
        time.sleep(self.seconds_per_word * len(reply.text.split()))
        return reply

    def stream(self, prompt: Prompt) -> Iterator[str | Reply]:
        reply = self.make_reply(prompt)
        for piece in re.findall(r"\s*\S+", reply.text):
            time.sleep(self.seconds_per_word)
            yield piece
        yield reply
