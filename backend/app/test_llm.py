"""The model may be slow, broken or wrong. The app must bear it (lessons 87 to 89)."""

import time
from collections.abc import Iterator

import pytest
from pydantic import BaseModel

from app import llm
from app.errors import AiAnswerUnusableError, AiNotReadyError
from app.fake_llm import FakeModel
from app.llm import CarefulModel, ClaudeModel, Message, Prompt, Reply, Tool, read_shape
from app.pretend_claude import PretendClaude, pretend_claude

HELLO = Prompt(rules="Be kind.", messages=[{"role": "user", "content": "Hello"}])
KEY = "not-a-real-key"


@pytest.fixture
def server() -> Iterator[PretendClaude]:
    with pretend_claude() as pretend:
        yield pretend


@pytest.fixture
def claude(server: PretendClaude) -> ClaudeModel:
    return ClaudeModel("claude-opus-5-6", KEY, server.address)


def test_a_question_and_its_answer(server: PretendClaude, claude: ClaudeModel) -> None:
    reply = claude.answer(HELLO)
    assert (reply.text, reply.tokens_in, reply.tokens_out) == ("Dune [1]", 100, 20)
    assert reply.stopped == "finished"
    [asked] = server.asked
    assert asked["system"] == "Be kind."
    assert asked["max_tokens"] == HELLO.most_tokens


def test_one_failure_is_repaired_by_a_second_try(
    server: PretendClaude, claude: ClaudeModel
) -> None:
    server.statuses = [529]
    assert claude.answer(HELLO).text == "Dune [1]"
    assert len(server.asked) == 2


@pytest.mark.parametrize(("status", "tries"), [(500, 2), (400, 1), (401, 1)])
def test_only_errors_that_may_pass_get_a_second_try(
    server: PretendClaude, claude: ClaudeModel, status: int, tries: int
) -> None:
    server.statuses = [status] * 5
    with pytest.raises(AiNotReadyError) as caught:
        claude.answer(HELLO)
    assert len(server.asked) == tries
    assert KEY not in str(caught.value)


def test_we_do_not_wait_for_ever(
    server: PretendClaude, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(llm, "PATIENCE", 0.2)
    monkeypatch.setattr(llm, "MORE_TRIES", 0)
    server.seconds = 1
    start = time.monotonic()
    with pytest.raises(AiNotReadyError, match="APITimeoutError"):
        ClaudeModel("claude-opus-5-6", KEY, server.address).answer(HELLO)
    assert time.monotonic() - start < 0.9


def test_the_words_come_one_after_another(
    server: PretendClaude, claude: ClaudeModel
) -> None:
    *pieces, reply = claude.stream(HELLO)
    assert "".join(map(str, pieces)).split() == ["Dune", "[1]"]
    assert isinstance(reply, Reply)
    assert (reply.tokens_in, reply.tokens_out) == (100, 20)
    assert server.asked[0]["stream"] is True


def test_who_leaves_stops_the_model(server: PretendClaude, claude: ClaudeModel) -> None:
    server.content = [{"type": "text", "text": "word " * 200}]
    server.seconds_per_piece = 0.01
    pieces = claude.stream(HELLO)
    next(pieces)
    pieces.close()
    time.sleep(0.3)
    assert server.pieces_sent < 100


class Stars(BaseModel):
    stars: int


def test_a_shape_and_a_tool_are_sent_along(
    server: PretendClaude, claude: ClaudeModel
) -> None:
    tool = Tool("count", "Count the stars", Stars)
    server.content = [
        {"type": "tool_use", "id": "toolu_1", "name": "count", "input": {"stars": 5}}
    ]
    server.stop_reason = "tool_use"
    prompt = Prompt("", HELLO.messages, shape=Stars, tools=(tool,))
    reply = claude.answer(prompt)
    [call] = reply.calls
    assert (call.id, call.name, call.inputs) == ("toolu_1", "count", {"stars": 5})
    [asked] = server.asked
    assert asked["output_config"]["format"]["type"] == "json_schema"
    assert asked["tools"][0]["strict"] is True
    # The reply can go back as it is, together with the result.
    result = {"type": "tool_result", "tool_use_id": "toolu_1", "content": "5"}
    messages: list[Message] = [
        *HELLO.messages,
        {"role": "assistant", "content": reply.raw},
        {"role": "user", "content": [result]},
    ]
    server.stop_reason, server.content = "end_turn", [{"type": "text", "text": "Five"}]
    assert claude.answer(Prompt("", messages, tools=(tool,))).text == "Five"
    assert server.asked[1]["messages"][1]["content"][0]["id"] == "toolu_1"


def test_a_call_that_was_cut_off_is_not_used(
    server: PretendClaude, claude: ClaudeModel
) -> None:
    server.content = [{"type": "tool_use", "id": "t", "name": "count", "input": {}}]
    server.stop_reason = "max_tokens"
    reply = claude.answer(HELLO)
    assert (reply.stopped, reply.calls) == ("too_long", ())


def test_only_a_few_may_ask_at_once() -> None:
    model = CarefulModel(FakeModel(), most_at_once=1)
    pieces = model.stream(HELLO)
    next(pieces)
    with pytest.raises(AiNotReadyError, match="seats"):
        model.answer(HELLO)
    pieces.close()  # the seat is free again
    assert model.answer(HELLO).stopped == "finished"


def test_after_five_failures_nobody_asks_for_a_while() -> None:
    fake = FakeModel([AiNotReadyError("down")] * 9)
    model = CarefulModel(fake)
    for _ in range(7):
        with pytest.raises(AiNotReadyError):
            model.answer(HELLO)
    assert len(fake.prompts) == 5


def test_the_log_shows_no_question(caplog: pytest.LogCaptureFixture) -> None:
    secret = Prompt("", [{"role": "user", "content": "I am so ill"}])
    CarefulModel(FakeModel()).answer(secret)
    assert "model=fake" in caplog.text
    assert "ill" not in caplog.text


@pytest.mark.parametrize(
    "reply",
    [
        Reply("five stars", 1, 1),
        Reply('{"stars": "many"}', 1, 1),
        Reply('{"stars": 5', 1, 1, "too_long"),
        Reply('{"stars": 5}', 1, 1, "refused"),
    ],
)
def test_an_answer_without_the_right_shape_is_refused(reply: Reply) -> None:
    with pytest.raises(AiAnswerUnusableError) as caught:
        read_shape(reply, Stars)
    assert "many" not in str(caught.value)


def test_the_guess_of_the_size_is_not_too_low() -> None:
    model = CarefulModel(FakeModel())
    prompt = Prompt("Rules", [{"role": "user", "content": "a quiet sea " * 200}])
    reply = model.answer(prompt)
    assert model.most_cost(prompt) >= model.cost(reply.tokens_in, reply.tokens_out)
