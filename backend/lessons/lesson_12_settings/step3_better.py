"""Step 3: check every setting before the app starts, and hide the secrets."""

from functools import lru_cache
from typing import Annotated, Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Everything that may differ between computers."""

    model_config = SettingsConfigDict(
        env_prefix="LIBRARY_",
        env_file=".env",
        # Without this, an error about a bad secret would print the secret.
        hide_input_in_errors=True,
    )

    environment: Literal["development", "production"] = "development"
    debug: bool = False
    max_books_per_page: Annotated[int, Field(ge=1, le=1_000)] = 100
    api_key: Annotated[SecretStr, Field(min_length=20)]


@lru_cache
def get_settings() -> Settings:
    """Read the settings once, and then give back the same object."""
    return Settings()


if __name__ == "__main__":
    settings = get_settings()
    print("The app has started.")
    print(settings)
