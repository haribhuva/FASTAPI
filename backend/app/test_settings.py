"""Tests for the settings."""

from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from app.settings import EXAMPLE_PASSWORD, Settings

EXAMPLE = Path(__file__).parent.parent / ".env.example"


@pytest.fixture(autouse=True)
def forget_the_real_settings(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Keep this computer's own settings out of the tests."""
    monkeypatch.chdir(tmp_path)
    for name in Settings.model_fields:
        monkeypatch.delenv(f"LIBRARY_{name.upper()}", raising=False)


def test_the_app_starts_without_any_settings() -> None:
    assert Settings().max_books_per_page == 100


def test_the_example_file_is_valid_and_complete() -> None:
    settings = Settings(_env_file=EXAMPLE)  # type: ignore[call-arg]
    assert settings.model_fields_set == set(Settings.model_fields)


def test_a_silly_setting_stops_the_app(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LIBRARY_MAX_BOOKS_PER_PAGE", "0")
    with pytest.raises(ValidationError):
        Settings()


def test_the_password_is_joined_but_never_printed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    address = "postgresql+psycopg://library@127.0.0.1:5433/library"
    monkeypatch.setenv("LIBRARY_DATABASE_URL", address)
    monkeypatch.setenv("LIBRARY_DATABASE_PASSWORD", "p@ss/word")
    settings = Settings()
    assert settings.database_address().password == "p@ss/word"
    assert "p@ss" not in f"{settings} {settings.database_address()}"


SAFE: dict[str, Any] = {
    "environment": "production",
    "database_password": "seven quiet otters",
    "secure_cookies": True,
    "allowed_hosts": ["library.example"],
    "allowed_origins": ["https://library.example"],
}


def test_safe_settings_may_go_on_the_internet() -> None:
    assert Settings(**SAFE).environment == "production"


@pytest.mark.parametrize(
    "change",
    [
        {"database_password": EXAMPLE_PASSWORD},
        {"database_password": "short"},
        {"database_password": "a" * 15},
        {"secure_cookies": False},
        {"allowed_hosts": ["*"]},
        {"allowed_hosts": []},
        {"allowed_hosts": [""]},
        {"allowed_hosts": ["*.example"]},
        {"allowed_origins": ["https://"]},
        {"allowed_origins": ["http://library.example"]},
        {"allowed_origins": ["*"]},
    ],
)
def test_dangerous_settings_stop_the_app(change: dict[str, Any]) -> None:
    with pytest.raises(ValidationError) as caught:
        Settings(**(SAFE | change))
    # The text may land in a log. It must not contain the password.
    assert str(change.get("database_password", "otters")) not in str(caught.value)
