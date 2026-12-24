"""Step 3: an app that refuses to start with dangerous settings."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

from lessons.lesson_60_misconfiguration.library import Settings
from lessons.lesson_60_misconfiguration.step1_works import make_app

KNOWN_PASSWORDS = {"", "admin", "password", "changeme", "secret"}


class DangerousSettingsError(Exception):
    pass


def problems(settings: Settings) -> list[str]:
    """Name everything that must not go on the internet. Never print a value."""
    if settings.environment == "local":
        return []
    password = settings.admin_password.get_secret_value()
    rules = {
        "debug must be off": not settings.debug,
        "admin_password is well known": password not in KNOWN_PASSWORDS,
        "admin_password needs 15 letters": len(password) >= 15,
        "allowed_hosts must not contain *": "*" not in settings.allowed_hosts,
        "secure_cookies must be on": settings.secure_cookies,
    }
    return [problem for problem, good in rules.items() if not good]


def make_public_app(settings: Settings) -> FastAPI:
    found = problems(settings)
    if found:
        raise DangerousSettingsError("; ".join(found))
    # Without this list of all routes, /docs is gone too.
    public_list = "/openapi.json" if settings.environment == "local" else None
    return make_app(settings, openapi_url=public_list)


if __name__ == "__main__":
    try:
        make_public_app(Settings(environment="production", debug=True))
    except DangerousSettingsError as error:
        print("the app does not start:", error)
    careful = Settings(
        environment="production",
        admin_password="seven quiet otters",
        allowed_hosts=["library.example"],
        secure_cookies=True,
    )
    client = TestClient(make_public_app(careful), raise_server_exceptions=False)
    print("an error page:", client.get("/books/99").text)
    print("list of all routes:", client.get("/openapi.json").status_code)
