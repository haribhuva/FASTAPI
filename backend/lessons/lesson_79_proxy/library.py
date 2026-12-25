"""Visitors behind a proxy, all inside of this program, without any network."""

from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

PROXY = "172.30.0.10"
app = FastAPI()


@app.get("/")
def who_are_you(request: Request) -> str:
    """What the app believes about the visitor."""
    return f"{request.client.host} came with {request.url.scheme}"


def through_the_proxy(app, visitor: str) -> str:  # noqa: ANN001
    """The proxy asks for the visitor, and writes down who it is."""
    client = TestClient(app, client=(PROXY, 50_000))
    headers = {"X-Forwarded-For": visitor, "X-Forwarded-Proto": "https"}
    return client.get("/", headers=headers).json()


def directly(app, visitor: str, forged: str) -> str:  # noqa: ANN001
    """Somebody goes around the proxy, and writes the header themselves."""
    client = TestClient(app, client=(visitor, 50_000))
    return client.get("/", headers={"X-Forwarded-For": forged}).json()
