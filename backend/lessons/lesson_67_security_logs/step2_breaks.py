"""Step 2: DO NOT USE IN PRODUCTION. Too much in the log, and nobody who looks."""

import logging

from lessons.lesson_67_security_logs.library import SECRET, visits
from lessons.lesson_67_security_logs.step1_works import log_in


class Paper(logging.Handler):
    """Collect the lines, as a file would."""

    def __init__(self) -> None:
        super().__init__()
        self.lines: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.lines.append(f"{record.levelname} {record.getMessage()}")


if __name__ == "__main__":
    paper = Paper()
    logger = logging.getLogger("lesson.login")
    logger.setLevel(logging.INFO)
    logger.addHandler(paper)
    for attempt in visits():
        log_in(attempt)
    print("lines in the log:            ", len(paper.lines))
    print("lines with Asha's password:  ", sum(SECRET in one for one in paper.lines))
    calm = all(line.startswith("INFO") for line in paper.lines)
    print("did anything ask for help?   ", "no" if calm else "yes")
