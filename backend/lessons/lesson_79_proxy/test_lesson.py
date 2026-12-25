"""These tests check the claims of lesson 79."""

import os
import re

import pytest
from fastapi.testclient import TestClient
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

from app.limits import Buckets, RateLimit
from app.settings import Settings
from lessons.lesson_79_proxy.library import (
    PROXY,
    app,
    directly,
    through_the_proxy,
)
from lessons.lesson_79_proxy.measure import BACKEND
from lessons.lesson_79_proxy.step2_breaks import believes_everybody
from lessons.lesson_79_proxy.step3_better import believes_the_proxy


def test_without_help_all_visitors_look_the_same() -> None:
    asha, ben = through_the_proxy(app, "203.0.113.7"), through_the_proxy(app, "1.2.3.4")
    assert asha == ben == f"{PROXY} came with http"


def test_the_proxy_is_believed() -> None:
    answer = through_the_proxy(believes_the_proxy, "203.0.113.7")
    assert answer == "203.0.113.7 came with https"


def test_a_forged_name_works_only_if_everybody_is_believed() -> None:
    forged = "203.0.113.7"
    assert directly(believes_everybody, "192.0.2.66", forged).startswith(forged)
    assert directly(believes_the_proxy, "192.0.2.66", forged).startswith("192.0.2.66")


def test_each_visitor_has_an_own_bucket_again() -> None:
    limited = RateLimit(app, Buckets(size=1, each_second=0.01))
    door = ProxyHeadersMiddleware(limited, trusted_hosts=[PROXY])
    client = TestClient(door, client=(PROXY, 50_000))
    codes = [
        client.get("/", headers={"X-Forwarded-For": visitor}).status_code
        for visitor in ("203.0.113.7", "203.0.113.7", "198.51.100.4")
    ]
    assert codes == [200, 429, 200]


def test_the_app_believes_exactly_the_address_of_our_proxy() -> None:
    text = (BACKEND / "compose.internet.yaml").read_text()
    believed = re.search(r"--forwarded-allow-ips=(\S+)", text)[1]
    assert believed == re.search(r"ipv4_address: (\S+)", text)[1] == PROXY


def test_the_settings_for_the_internet_are_accepted(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    text = (BACKEND / "compose.internet.yaml").read_text()
    block = text.split("environment: &internet-settings\n")[1].split("    #")[0]
    # The worker needs the same ones, or it would refuse to start.
    assert "environment: *internet-settings" in text.split("  worker:\n")[1]
    for key in [key for key in os.environ if key.startswith("LIBRARY_")]:
        monkeypatch.delenv(key)
    monkeypatch.setenv("LIBRARY_DATABASE_PASSWORD", "only for this one test")
    for key, value in re.findall(r"(LIBRARY_\w+): (.+)", block):
        value = re.sub(r"\$\{LIBRARY_DOMAIN[^}]*\}", "library.example", value)
        monkeypatch.setenv(key, value.strip("'"))
    settings = Settings(_env_file=None)
    assert settings.environment == "production"
    assert settings.allowed_hosts == ["library.example", "127.0.0.1"]
    assert settings.allowed_origins == ["https://library.example"]
