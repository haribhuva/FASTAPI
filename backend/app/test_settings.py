"""Tests for the settings."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from app.settings import Settings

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
    settings = Settings(_env_file=EXAMPLE)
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
