"""Step 2: DO NOT USE IN PRODUCTION. First stop the old version, then start the new."""

from lessons.lesson_80_release.library import Copy, Crowd, Door


def release(door: Door, version: str, port: int) -> None:
    for copy in door.copies:
        copy.stop()
    door.copies = [Copy(version, port)]


def play(version: str, port: int) -> dict[str, int]:
    """Release this version while a crowd is coming."""
    door = Door()
    door.copies = [Copy("1", port)]
    door.copies[0].is_ready()
    with Crowd(door) as crowd:
        release(door, version, port + 1)
        door.copies[0].is_ready(seconds=3)
    door.copies[0].stop()
    return crowd.count()


if __name__ == "__main__":
    print("answers:", play("2", port=8810))
