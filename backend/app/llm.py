"""Ask a language model, without letting it harm the app (lessons 87 to 89).

The rest of the app knows only Prompt, Reply and Model. So another provider means
one more class here, and no change anywhere else.
"""

import logging
import time
from collections.abc import Generator, Iterator
from dataclasses import dataclass
from threading import BoundedSemaphore
from typing import TYPE_CHECKING, Annotated, Any, Literal, Protocol, TypedDict

from fastapi import Depends
from pydantic import BaseModel, ValidationError

from app.breaker import Breaker
from app.errors import AiAnswerUnusableError, AiNotReadyError
from app.metrics import ai_seconds, ai_tokens
from app.once import once
from app.settings import get_settings

if TYPE_CHECKING:
    from anthropic.types import Message as ClaudeMessage

logger = logging.getLogger("library.ai")

# What a token costs, in millionths of a dollar. $4 for a million tokens is 4 for one.
# Prices change. Compare them with the page of the provider before you trust them.
PRICES = {"claude-opus-5-6": (4, 20), "fake": (4, 20)}  # we send, it writes

# Each question holds a thread while it waits, and the app has about 40 of them.
MOST_AT_ONCE = 10
# How long we wait for a sign of life. The SDK tries once more after a failure.
PATIENCE = 20.0
MORE_TRIES = 1

Stopped = Literal["finished", "too_long", "wants_tools", "refused", "bad_shape"]


@dataclass(frozen=True)
class Tool:
    """Something that the model may ask us to do. We do it, not the model."""

    name: str
    description: str
    inputs: type[BaseModel]


@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    inputs: object  # written by the model, so check it before you use it


class Message(TypedDict):
    """One turn of the conversation: a text, or blocks as the provider wants them."""

    role: Literal["user", "assistant"]
    content: Any


@dataclass(frozen=True)
class Prompt:
    """Everything that the model sees. It remembers nothing from the last time."""

    rules: str
    messages: list[Message]
    most_tokens: int = 4_000
    shape: type[BaseModel] | None = None
    tools: tuple[Tool, ...] = ()

    def size(self) -> int:
        """About how many tokens this is. English has about 4 letters in each.

        We count 3, so that the guess is rather too high than too low.
        """
        extra = [str(tool.inputs.model_json_schema()) for tool in self.tools]
        if self.shape:
            extra.append(str(self.shape.model_json_schema()))
        letters = len(self.rules) + len(str(self.messages)) + sum(map(len, extra))
        return letters // 3 + 1


@dataclass(frozen=True)
class Reply:
    text: str
    tokens_in: int
    tokens_out: int
    stopped: Stopped = "finished"
    calls: tuple[ToolCall, ...] = ()
    # The reply as the provider wrote it. It must go back unchanged after a tool.
    raw: Any = None


class Model(Protocol):
    """What every provider must be able to do."""

    name: str

    def answer(self, prompt: Prompt) -> Reply: ...

    def stream(self, prompt: Prompt) -> Iterator[str | Reply]:
        """Pieces of the text, and at the very end the whole reply."""
        ...


class ClaudeModel:
    """The real one. It needs a key, and it costs money."""

    STOPPED: dict[str, Stopped] = {
        "end_turn": "finished",
        "tool_use": "wants_tools",
        "max_tokens": "too_long",
        "model_context_window_exceeded": "too_long",
        "refusal": "refused",
        "schema_enforcement_failed": "bad_shape",
    }

    def __init__(self, name: str, key: str = "", address: str | None = None) -> None:
        # Only here, so that the app also starts without this package.
        import anthropic

        self.name = name
        self.errors = anthropic
        self.client = anthropic.Anthropic(
            api_key=key or None,
            base_url=address,
            timeout=PATIENCE,
            max_retries=MORE_TRIES,
        )

    def options(self, prompt: Prompt) -> dict[str, Any]:
        options: dict[str, Any] = {
            "model": self.name,
            "max_tokens": prompt.most_tokens,
            "system": prompt.rules,
            "messages": prompt.messages,
            # Our questions are easy. More effort would mean more tokens and more time.
            "output_config": {"effort": "low"},
        }
        if prompt.shape:
            options["output_config"]["format"] = {
                "type": "json_schema",
                "schema": self.errors.transform_schema(prompt.shape),
            }
        if prompt.tools:
            options["tools"] = [
                {
                    "name": tool.name,
                    "description": tool.description,
                    "input_schema": self.errors.transform_schema(tool.inputs),
                    "strict": True,
                }
                for tool in prompt.tools
            ]
        return options

    def read(self, message: ClaudeMessage) -> Reply:
        """Turn the message of the SDK into our own Reply."""
        blocks = message.content
        stopped = self.STOPPED.get(message.stop_reason or "", "bad_shape")
        calls = tuple(
            ToolCall(block.id, block.name, block.input)
            for block in blocks
            # After any other end, a call may be cut off in the middle.
            if block.type == "tool_use" and stopped == "wants_tools"
        )
        return Reply(
            text="".join(block.text for block in blocks if block.type == "text"),
            tokens_in=message.usage.input_tokens,
            tokens_out=message.usage.output_tokens,
            stopped=stopped,
            calls=calls,
            raw=blocks,
        )

    def not_ready(self, error: Exception) -> AiNotReadyError:
        # After a time limit, nobody knows whether the model has written something.
        slow = isinstance(error, self.errors.APITimeoutError)
        return AiNotReadyError(type(error).__name__, maybe_paid=slow)

    def answer(self, prompt: Prompt) -> Reply:
        try:
            return self.read(self.client.messages.create(**self.options(prompt)))
        except self.errors.APIError as error:
            raise self.not_ready(error) from error

    def stream(self, prompt: Prompt) -> Generator[str | Reply]:
        try:
            # "with" closes the line if our visitor leaves. Then the model stops, too.
            with self.client.messages.stream(**self.options(prompt)) as line:
                yield from line.text_stream
                yield self.read(line.get_final_message())
        except self.errors.APIError as error:
            raise self.not_ready(error) from error


class CarefulModel:
    """Any model, but with a limit, a fuse and numbers for the metrics."""

    def __init__(
        self, model: Model, most_at_once: int = MOST_AT_ONCE, rest: float = 10
    ) -> None:
        self.model = model
        self.name = model.name
        self.seats = BoundedSemaphore(most_at_once)
        self.breaker = Breaker(rest=rest)

    def cost(self, tokens_in: int, tokens_out: int) -> int:
        """In millionths of a dollar. An unknown model has no price: that is a bug."""
        for_in, for_out = PRICES[self.name]
        return tokens_in * for_in + tokens_out * for_out

    def most_cost(self, prompt: Prompt) -> int:
        """What this question costs if the model writes as much as it may."""
        return self.cost(prompt.size(), prompt.most_tokens)

    def take_seat(self) -> None:
        if not self.breaker.may_ask():
            raise AiNotReadyError("the fuse is blown")
        # Do not wait for a seat. A waiting visitor would hold a thread as well.
        if not self.seats.acquire(blocking=False):
            raise AiNotReadyError("all seats are taken")

    def note(self, reply: Reply, start: float) -> None:
        self.breaker.worked()
        seconds = time.monotonic() - start
        ai_seconds.observe(seconds)
        ai_tokens.labels("in").inc(reply.tokens_in)
        ai_tokens.labels("out").inc(reply.tokens_out)
        # Never the question or the answer. They are private (lesson 67).
        logger.info(
            "model=%s in=%s out=%s stopped=%s %.1f s",
            *(self.name, reply.tokens_in, reply.tokens_out, reply.stopped, seconds),
        )

    def note_failure(self, error: AiNotReadyError) -> None:
        logger.warning("no answer from the model: %s", error)
        if self.breaker.failed():
            logger.error("the model does not answer. We stop asking for a while")

    def answer(self, prompt: Prompt) -> Reply:
        self.take_seat()
        start = time.monotonic()
        try:
            reply = self.model.answer(prompt)
        except AiNotReadyError as error:
            self.note_failure(error)
            raise
        finally:
            self.seats.release()
        self.note(reply, start)
        return reply

    def stream(self, prompt: Prompt) -> Generator[str | Reply]:
        self.take_seat()
        start = time.monotonic()
        try:
            for piece in self.model.stream(prompt):
                if isinstance(piece, Reply):
                    self.note(piece, start)
                yield piece
        except AiNotReadyError as error:
            self.note_failure(error)
            raise
        finally:
            self.seats.release()


def read_shape[T: BaseModel](reply: Reply, shape: type[T]) -> T:
    """Check an answer that should have a shape. Never trust it (lesson 89)."""
    if reply.stopped != "finished":
        raise AiAnswerUnusableError(reply.stopped)
    try:
        return shape.model_validate_json(reply.text)
    except ValidationError as error:
        # Not the values: they come from people, and this may land in a log.
        raise AiAnswerUnusableError(f"{error.error_count()} fields") from None


def make_model() -> Model:
    settings = get_settings()
    if settings.ai_provider == "claude":
        return ClaudeModel(settings.ai_model, settings.ai_key.get_secret_value())
    from app.fake_llm import FakeModel

    return FakeModel()


@once
def get_model() -> CarefulModel:
    """One for the whole program, so that all visitors share the seats and the fuse."""
    model = CarefulModel(make_model())
    model.cost(0, 0)  # an unknown price must stop us now, and not after a bill
    return model


AppModel = Annotated[CarefulModel, Depends(get_model)]
