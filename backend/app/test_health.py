"""Tests for the health checks, the metrics and the log lines for machines."""

import json
import logging
import sys
import urllib.request

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from prometheus_client import REGISTRY
from sqlalchemy.orm import sessionmaker

from app.database import make_engine, open_database
from app.main import app
from app.metrics import show_metrics
from app.request_facts import JsonLines
from app.settings import get_settings


def count(route: str, status: str, method: str = "GET") -> float:
    labels = {"method": method, "route": route, "status": status}
    return REGISTRY.get_sample_value("library_visit_seconds_count", labels) or 0


def test_a_healthy_app(client: TestClient) -> None:
    assert client.get("/health/live").json() == {"status": "alive"}
    assert client.get("/health/ready").json() == {"status": "ready"}


def test_without_a_database_the_app_lives_but_is_not_ready(client: TestClient) -> None:
    nowhere = make_engine(
        "postgresql+psycopg://library@127.0.0.1:1/x",
        connect_args={"connect_timeout": 1},
    )
    app.dependency_overrides[open_database] = lambda: sessionmaker(nowhere)
    with TestClient(app, base_url="https://localhost") as visitor:
        assert visitor.get("/health/live").status_code == 200
        answer = visitor.get("/health/ready")
    assert (answer.status_code, answer.json()["code"]) == (503, "not_ready")
    assert "127.0.0.1" not in answer.text


def test_good_health_is_not_worth_a_line(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    client.get("/health/live")
    assert not [r for r in caplog.records if r.name == "library.visits"]


def test_all_books_are_counted_under_one_route(client: TestClient) -> None:
    before = count("/books/{book_id}", "200")
    client.get("/books/1")
    client.get("/books/2")
    assert count("/books/{book_id}", "200") == before + 2


def test_a_stranger_cannot_invent_labels(client: TestClient) -> None:
    before = count("other", "404")
    client.get("/invented-1")
    client.get("/invented-2")
    assert count("other", "404") == before + 2
    before = count("other", "405", method="other") + count("other", "404", "other")
    client.request("INVENTED", "/invented-3")
    after = count("other", "405", method="other") + count("other", "404", "other")
    assert after == before + 1


def test_the_numbers_have_a_door_of_their_own(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert client.get("/metrics").status_code == 404
    monkeypatch.setattr(get_settings(), "metrics_port", 8799)
    with TestClient(FastAPI(lifespan=show_metrics)):
        with urllib.request.urlopen("http://127.0.0.1:8799/metrics") as page:
            assert b"library_visit_seconds_bucket" in page.read()
    with pytest.raises(OSError, match="refused"):
        urllib.request.urlopen("http://127.0.0.1:8799/metrics")


def test_a_line_for_machines_is_one_json_object() -> None:
    try:
        raise RuntimeError("first line\nsecond line")
    except RuntimeError:
        crash = sys.exc_info()
    record = logging.LogRecord("library", 40, "", 1, "a %s\nb", ("x",), crash)
    record.facts = {"status": 500}
    line = JsonLines().format(record)
    assert "\n" not in line
    read = json.loads(line)
    assert (read["message"], read["status"], read["level"]) == ("a x\nb", 500, "ERROR")
    assert "RuntimeError: first line\nsecond line" in read["error"]


def test_a_visit_has_its_facts_in_fields(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    client.get("/books/1?word=private")
    visit = next(r for r in caplog.records if r.name == "library.visits")
    line = json.loads(JsonLines().format(visit))
    assert (line["method"], line["path"], line["status"]) == ("GET", "/books/1", 200)
    assert "private" not in str(line)
