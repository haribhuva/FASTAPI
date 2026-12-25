"""Step 3: start the new version beside the old one, and look before you change."""

from lessons.lesson_80_release.library import Copy, Crowd, Door


def release(door: Door, version: str, port: int, patience: float = 5) -> bool:
    """Return False, and change nothing, if the new version is not well."""
    new = Copy(version, port)
    if not new.is_ready(patience):
        new.stop()
        return False
    old = door.copies
    door.copies = [new]  # from now on, new visitors go to the new version
    for copy in old:
        copy.stop()  # politely: whoever is inside is still served (lesson 75)
    return True


def play(version: str, port: int, patience: float = 5) -> tuple[bool, dict[str, int]]:
    door = Door()
    door.copies = [Copy("1", port)]
    door.copies[0].is_ready()
    with Crowd(door) as crowd:
        worked = release(door, version, port + 1, patience)
    for copy in door.copies:
        copy.stop()
    return worked, crowd.count()


if __name__ == "__main__":
    print("version 2:     ", play("2", port=8812))
    print("broken version:", play("broken", port=8814, patience=2))
