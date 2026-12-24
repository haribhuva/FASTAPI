"""Settings that may differ between computers. See .env.example."""

from functools import lru_cache
from typing import Annotated

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """The Smart Library's settings. Each name starts with LIBRARY_ outside the code."""

    model_config = SettingsConfigDict(
        env_prefix="LIBRARY_",
        env_file=".env",
        # Ready for our first secret: errors will not print the values.
        hide_input_in_errors=True,
    )

    # At least 10, because /books shows 10 books when nobody asks for a limit.
    max_books_per_page: Annotated[int, Field(ge=10, le=1_000)] = 100
    database_url: str = "sqlite:///library.db"


@lru_cache
def get_settings() -> Settings:
    """Read the settings once, and then give back the same object."""
    return Settings()
