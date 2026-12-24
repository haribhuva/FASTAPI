"""The attacker's tests. TRY=step2_breaks runs them against the weak version."""

import importlib
import os

import httpx2
import pytest
from fastapi.testclient import TestClient

from lessons.lesson_59_access_ssrf import step3_better
from lessons.lesson_59_access_ssrf.library import inner_server
from lessons.lesson_59_access_ssrf.step1_works import picture_shop
from lessons.lesson_59_access_ssrf.step3_better import (
    MOST_BYTES,
    ForbiddenAddressError,
    check_address,
    fetch_picture,
)

step = os.environ.get("TRY", "step3_better")
client = TestClient(
    importlib.import_module(f"lessons.lesson_59_access_ssrf.{step}").app
)
GOOD = "https://covers.example/dune.png"


@pytest.mark.parametrize("path", ["/members", "/members/export"])
def test_only_librarians_open_the_office(path: str) -> None:
    assert client.get(path).status_code == 401
    assert client.get(path, headers={"X-Name": "asha"}).status_code == 403
    assert client.get(path, headers={"X-Name": "libby"}).status_code == 200


def test_the_app_does_not_visit_inner_servers() -> None:
    with inner_server() as address:
        answer = client.post(
            "/covers", params={"address": address}, headers={"X-Name": "asha"}
        )
    assert answer.status_code == 422
    assert "4711" not in answer.text


@pytest.mark.parametrize(
    "address",
    [
        "http://covers.example/dune.png",
        "https://evil.example/dune.png",
        "https://covers.example.evil.example/dune.png",
        "https://covers.example@evil.example/dune.png",
        "https://covers.example:8443/dune.png",
        "https://127.0.0.1/",
        "https://[::1]/",
        "file:///etc/passwd",
        "https://[broken",
        "",
    ],
)
def test_strange_addresses_are_refused(address: str) -> None:
    with pytest.raises(ForbiddenAddressError):
        check_address(address, find=lambda host: ["1.1.1.1"])


@pytest.mark.parametrize("inner", ["127.0.0.1", "10.0.0.5", "169.254.169.254", "::1"])
def test_a_known_name_must_not_lead_inside(inner: str) -> None:
    with pytest.raises(ForbiddenAddressError):
        check_address(GOOD, find=lambda host: ["1.1.1.1", inner])


def answers(response: httpx2.Response) -> httpx2.MockTransport:
    return httpx2.MockTransport(lambda request: response)


def test_an_unreadable_address_is_no_crash(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(step3_better, "check_address", lambda address, find: address)
    answer = TestClient(step3_better.app).post(
        "/covers",
        params={"address": "https://covers.example/\0"},
        headers={"X-Name": "asha"},
    )
    assert answer.status_code == 422


def test_only_a_normal_picture_comes_back(monkeypatch: pytest.MonkeyPatch) -> None:
    find = lambda host: ["1.1.1.1"]  # noqa: E731
    assert fetch_picture(GOOD, httpx2.MockTransport(picture_shop), find)
    monkeypatch.setattr(step3_better, "LONGEST_VISIT", -1)  # a very slow shop
    with pytest.raises(ForbiddenAddressError):
        fetch_picture(GOOD, httpx2.MockTransport(picture_shop), find)
    monkeypatch.undo()
    moved = httpx2.Response(302, headers={"Location": "http://127.0.0.1/"})
    huge = httpx2.Response(200, content=b"a" * (MOST_BYTES + 1))
    for response in (moved, huge):
        with pytest.raises(ForbiddenAddressError):
            fetch_picture(GOOD, answers(response), find)
