"""Settings that may differ between computers. See .env.example."""

from functools import lru_cache
from typing import Annotated, Literal, Self

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL, make_url

# The one from .env.example. Everybody knows it.
EXAMPLE_PASSWORD = "choose-a-long-password"


class Settings(BaseSettings):
    """The Smart Library's settings. Each name starts with LIBRARY_ outside the code."""

    model_config = SettingsConfigDict(
        env_prefix="LIBRARY_",
        env_file=".env",
        # The password is a secret, so errors must not print the values.
        hide_input_in_errors=True,
    )

    # "production" means: on the internet. Then dangerous settings are refused.
    environment: Literal["local", "production"] = "local"

    # At least 10, because /books shows 10 books when nobody asks for a limit.
    max_books_per_page: Annotated[int, Field(ge=10, le=1_000)] = 100
    # One member may have this many books at the same time (lesson 64).
    max_loans_per_member: Annotated[int, Field(ge=1, le=100)] = 5
    database_url: str = "sqlite:///library.db"
    database_password: SecretStr = SecretStr("")

    # One copy of the app never opens more connections than this. All copies together
    # must stay below the limit of the server, which is 100 by default (lesson 46).
    database_pool_size: Annotated[int, Field(ge=1, le=50)] = 5

    # Where to remember expensive answers (lesson 72). Empty means: remember nothing.
    redis_url: str = ""

    # "text" is for people, "json" for programs that collect logs (lesson 76).
    log_format: Literal["text", "json"] = "text"
    # The door for the program that watches the app (lesson 77). 0 means: no door.
    metrics_port: Annotated[int, Field(ge=0, le=65_535)] = 0
    metrics_address: str = "127.0.0.1"

    # Who writes the answers of "Ask the Librarian" (lesson 87). "fake" costs nothing
    # and needs no key. "claude" is real: it needs a key, and every answer costs money.
    ai_provider: Literal["fake", "claude"] = "fake"
    ai_model: str = "claude-opus-5-6"
    ai_key: SecretStr = SecretStr("")
    # Who turns texts into numbers (lesson 90). "local" is a small real model.
    ai_meaning: Literal["fake", "local"] = "fake"
    # What one member, and all together, may spend in a day, in US cents (lesson 96).
    ai_cents_per_member: Annotated[int, Field(ge=0)] = 50
    ai_cents_for_all: Annotated[int, Field(ge=0)] = 500

    # The name of the website. Only Compose and the proxy need it (lesson 79). It stands
    # here because an unknown name in .env stops the app, to protect us from typos.
    domain: str = "localhost"

    # Names under which visitors may reach the app, and websites that may use it from
    # a browser (lesson 51). In .env, a list is written like this: ["a", "b"]
    allowed_hosts: list[str] = ["localhost", "127.0.0.1"]
    allowed_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    # Browsers send the login cookie only over HTTPS, and to this computer itself.
    secure_cookies: bool = True
    # Each address may send this many requests at once, and then so many each second.
    burst_of_requests: Annotated[int, Field(ge=1)] = 60
    requests_per_second: Annotated[float, Field(gt=0)] = 10

    @model_validator(mode="after")
    def refuse_dangerous_settings(self) -> Self:
        """Better no app than an open one (lesson 60). The texts name no values."""
        if self.environment == "local":
            return self
        password = self.database_password.get_secret_value()
        rules = {
            "database_password needs at least 15 letters of your own": (
                len(password) >= 15
                and len(set(password)) >= 5
                and EXAMPLE_PASSWORD not in password
            ),
            "secure_cookies must be true": self.secure_cookies,
            "allowed_hosts must name your hosts": (
                bool(self.allowed_hosts)
                and all(host and "*" not in host for host in self.allowed_hosts)
            ),
            "allowed_origins must begin with https://": all(
                origin.startswith("https://") and len(origin) > 8
                for origin in self.allowed_origins
            ),
        }
        problems = [problem for problem, good in rules.items() if not good]
        if problems:
            raise ValueError("; ".join(problems))
        return self

    def database_address(self) -> URL:
        """Join the address and the password. A SQLite file has no password."""
        address = make_url(self.database_url)
        if address.host is None:
            return address
        return address.set(password=self.database_password.get_secret_value())


@lru_cache
def get_settings() -> Settings:
    """Read the settings once, and then give back the same object."""
    return Settings()
