"""The settings of a small app, as they stand in the environment."""

from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SMALL_", hide_input_in_errors=True)

    environment: Literal["local", "production"] = "local"
    debug: bool = False
    admin_password: SecretStr = SecretStr("admin")
    allowed_hosts: list[str] = ["*"]
    secure_cookies: bool = False
