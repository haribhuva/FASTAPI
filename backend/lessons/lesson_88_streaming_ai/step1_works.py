"""Step 1: the words come one after another."""

import time

from app.fake_llm import FakeModel
from app.llm import Prompt, Reply

TEXT = "Dune plays on a desert planet where a precious spice is found."

if __name__ == "__main__":
    model = FakeModel([TEXT], seconds_per_word=0.1)
    start = time.perf_counter()
    for piece in model.stream(Prompt("", [{"role": "user", "content": "Dune?"}])):
        seconds = time.perf_counter() - start
        if isinstance(piece, Reply):
            print(f"{seconds:.1f} s: the end. {piece.tokens_out} tokens")
        else:
            print(f"{seconds:.1f} s: {piece!r}")
