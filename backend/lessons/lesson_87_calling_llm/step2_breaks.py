"""Step 2: wait as long as it takes, for as many as there are.

DO NOT USE IN PRODUCTION.
"""

import json
import os
import urllib.request

from fastapi import FastAPI

app = FastAPI(title="Waits for ever")


@app.get("/ask")
def ask(question: str) -> dict[str, str]:
    body = {"max_tokens": 1_000, "messages": [{"role": "user", "content": question}]}
    request = urllib.request.Request(
        os.environ["PRETEND_ADDRESS"] + "/v1/messages",
        data=json.dumps(body).encode(),
    )
    with urllib.request.urlopen(request) as answer:  # no timeout!
        return {"answer": json.load(answer)["content"][0]["text"]}


@app.get("/books")
def books() -> list[str]:
    """It has nothing to do with the model. But it needs a thread, too."""
    return ["Dune", "Emma", "Kim"]
