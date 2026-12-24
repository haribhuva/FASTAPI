"""Step 3: give the connection back early, and limit every kind of waiting."""

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import DBAPIError

from app.practice_database import practice_database
from lessons.lesson_46_pool.library import (
    all_at_once,
    ask_other_library,
    quick_question,
)

LIMITS = "-c statement_timeout=500 -c idle_in_transaction_session_timeout=500"


def wait_without_connection(engine: Engine) -> None:
    quick_question(engine)  # the connection goes back at the end of "with"
    ask_other_library()


def endless_question(engine: Engine) -> str:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT pg_sleep(60)"))
    except DBAPIError as error:
        return str(error.orig).splitlines()[0]
    return "it ended by itself"


def server_restarts(engine: Engine) -> str:
    """Cut the connection that waits in the pool, as a restart would do."""
    with engine.connect() as connection:
        number = connection.scalar(text("SELECT pg_backend_pid()"))
    office = create_engine(engine.url)
    with office.connect() as connection:
        connection.execute(text("SELECT pg_terminate_backend(:n)"), {"n": number})
    office.dispose()
    try:
        for _ in range(engine.pool.size()):  # use every connection of the pool once
            quick_question(engine)
    except DBAPIError as error:
        return type(error).__name__
    return "nobody noticed"


if __name__ == "__main__":
    with practice_database(
        pool_size=3,
        max_overflow=0,
        pool_timeout=1,
        pool_pre_ping=True,
        connect_args={"options": LIMITS},
    ) as engine:
        answers, needed = all_at_once(engine, wait_without_connection, visitors=30)
        print(dict(answers), f"after {needed:.2f} s")
        print(endless_question(engine))
        print("the server was restarted:", server_restarts(engine))
