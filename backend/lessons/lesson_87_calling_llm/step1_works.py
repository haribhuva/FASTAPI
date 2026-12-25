"""Step 1: one question to a model. Without a key, and without money."""

from app.fake_llm import FakeModel
from app.llm import Prompt

if __name__ == "__main__":
    prompt = Prompt(
        rules="You are a friendly librarian.",
        messages=[{"role": "user", "content": "Hello!"}],
        most_tokens=100,
    )
    reply = FakeModel().answer(prompt)
    print(reply.text)
    print(f"in {reply.tokens_in}, out {reply.tokens_out}, stopped: {reply.stopped}")
