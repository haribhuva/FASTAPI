"""Step 3: lines with fields, and one question for each decision."""

import json

from lessons.lesson_76_logs_health.library import VISITS, Copy, Database, Guard, Visit


def line(visit: Visit) -> str:
    request, method, path, status, needed = visit
    facts = {
        "level": "INFO",
        "request_id": request,
        "method": method,
        "path": path,
        "status": status,
        "ms": needed,
    }
    return json.dumps(facts)


def live(copy: Copy) -> bool:
    """Would a restart help? Only if the app itself cannot answer any more."""
    return True


def ready(copy: Copy) -> bool:
    """Can this copy serve visitors now?"""
    return copy.database.well


if __name__ == "__main__":
    lines = [line(visit) for visit in VISITS]
    print(lines[2])
    visits = [json.loads(one) for one in lines]
    print("status 500:", [v["request_id"] for v in visits if v["status"] == 500])
    print("over 1 s:  ", [v["request_id"] for v in visits if v["ms"] > 1000])

    database = Database()
    copies = [Copy(database) for _ in range(4)]
    guard = Guard(copies, alive=live, ready=ready)
    print("a good day:       ", guard.look(), "copies get visitors")
    database.well = False
    for _ in range(10):
        guard.look()
    print("without database: ", guard.look(), "copies get visitors")
    database.well = True
    print("well again:       ", guard.look(), "copies get visitors")
    print("starts of each copy:", [copy.starts for copy in copies])
