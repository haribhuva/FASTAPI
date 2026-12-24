"""Step 1: allow our own frontend to read the answers."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from lessons.lesson_51_browser_rules.library import (
    FRONTEND,
    STRANGER,
    make_app,
    may_page_read,
)


def friendly_app() -> FastAPI:
    app = make_app()
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[FRONTEND],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Content-Type"],
    )
    return app


if __name__ == "__main__":
    print("without a rule, our frontend:", may_page_read(make_app(), FRONTEND))
    print("with a rule, our frontend:   ", may_page_read(friendly_app(), FRONTEND))
    print("with a rule, a stranger:     ", may_page_read(friendly_app(), STRANGER))
