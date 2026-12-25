"""Many vectors, and how good an answer is, compared with the true one."""

import statistics
import time
from collections.abc import Sequence

import numpy as np
from sqlalchemy import Connection, Engine, text

from lessons.lesson_90_embeddings.library import fill, make_vectors, practice_texts

__all__ = ["ask", "build", "fill", "make_vectors", "practice_texts", "true_answers"]

NEAREST = "SELECT id FROM texts {where} ORDER BY meaning <=> :vector LIMIT 10"


def as_text(vector: np.ndarray) -> str:
    return "[" + ",".join(f"{number:.6f}" for number in vector) + "]"


def ask(
    connection: Connection, vectors: np.ndarray, where: str = ""
) -> tuple[list[set[int]], float]:
    """The ten nearest for each question, and the median time in milliseconds."""
    question = text(NEAREST.format(where=where))
    # After five times, psycopg lets PostgreSQL keep the plan. Then a changed setting,
    # such as "no index", would have no effect. Here we want a new plan each time.
    connection.connection.driver_connection.prepare_threshold = None
    answers, times = [], []
    for vector in vectors:
        start = time.perf_counter()
        rows = connection.execute(question, {"vector": as_text(vector)}).scalars()
        answers.append(set(rows))
        times.append(time.perf_counter() - start)
    return answers, statistics.median(times) * 1000


def true_answers(
    connection: Connection, vectors: np.ndarray, where: str = ""
) -> tuple[list[set[int]], float]:
    """Compare with every row, as if there were no index."""
    connection.execute(text("SET LOCAL enable_indexscan = off"))
    result = ask(connection, vectors, where)
    connection.execute(text("SET LOCAL enable_indexscan = on"))
    return result


def recall(found: Sequence[set[int]], true: Sequence[set[int]]) -> float:
    """How many of the really nearest texts did we find?"""
    hits = sum(len(one & other) for one, other in zip(found, true, strict=True))
    return hits / sum(len(one) for one in true)


def build(engine: Engine) -> float:
    """Make the index. Return the seconds."""
    start = time.perf_counter()
    with engine.begin() as connection:
        connection.execute(text("SET LOCAL maintenance_work_mem = '512MB'"))
        connection.execute(
            text(
                "CREATE INDEX near ON texts USING hnsw (meaning vector_cosine_ops) "
                "WITH (m = 16, ef_construction = 64)"
            )
        )
    return time.perf_counter() - start
