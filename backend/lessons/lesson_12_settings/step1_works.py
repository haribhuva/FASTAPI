"""Step 1: read settings from outside the code, and check them."""

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Everything that may differ between computers."""

    model_config = SettingsConfigDict(env_prefix="LIBRARY_")

    name: str = "Smart Library"
    max_books_per_page: int = 100
    mail_password: SecretStr


if __name__ == "__main__":
    settings = Settings()
    print("Name:", settings.name)
    print("Books per page:", settings.max_books_per_page)
    print("Mail password:", settings.mail_password)
