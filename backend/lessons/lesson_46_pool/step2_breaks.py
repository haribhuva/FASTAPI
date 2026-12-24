"""Step 2: DO NOT USE IN PRODUCTION. Hold a connection while you wait for others."""

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import OperationalError

from app.practice_database import practice_database
from lessons.lesson_46_pool.library import all_at_once, ask_other_library


def hold_and_wait(engine: Engine) -> None:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
        ask_other_library()  # The mistake: the connection does nothing here.


def too_many_for_the_server(engine: Engine) -> str:
    """Open connections until the server refuses."""
    greedy = create_engine(engine.url, pool_size=200)
    connections = []
    try:
        while True:
            connections.append(greedy.connect())
    except OperationalError as error:
        reason = str(error.orig).split("FATAL:")[-1].strip().splitlines()[0]
        return f"after {len(connections)} connections: {reason}"
    finally:
        for connection in connections:
            connection.close()
        greedy.dispose()


if __name__ == "__main__":
    with practice_database(pool_size=3, max_overflow=0, pool_timeout=1) as engine:
        answers, needed = all_at_once(engine, hold_and_wait, visitors=30)
        print(dict(answers), f"after {needed:.2f} s")
        print(too_many_for_the_server(engine))
