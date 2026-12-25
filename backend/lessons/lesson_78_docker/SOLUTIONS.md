# Lesson 78: Solutions

## Easy

1. `COPY migrations`, and everything below it, also `COPY app`.
2. `COPY app`, and everything below it.
3. None. The file is not copied at all. It is not even allowed in `.dockerignore`.

## Medium

`my_inspector.py`:

```python
from pathlib import Path

from lessons.lesson_78_docker.library import instructions

DATABASES = {"5432", "6379"}


def more_problems(dockerfile: Path) -> list[str]:
    found = []
    for word, rest in instructions(dockerfile):
        if word == "ADD" and rest.startswith(("http://", "https://")):
            found.append("a file from the internet that nobody checks")
        if word == "EXPOSE" and DATABASES & set(rest.split()):
            found.append("a door for a database")
        if word == "COPY" and rest.split() in ([".", "."], [".", "./"]):
            found.append("the whole folder is copied")
    return found
```

`test_my_inspector.py`:

```python
from pathlib import Path

from lessons.lesson_78_docker.library import GOOD
from lessons.lesson_78_docker.my_inspector import more_problems


def test_three_mistakes(tmp_path: Path) -> None:
    recipe = tmp_path / "Dockerfile"
    recipe.write_text(
        "FROM python:3.14.4-slim\n"
        "ADD https://example.com/tool.sh /tool.sh\n"
        "COPY . .\n"
        "EXPOSE 8000 5432\n"
    )
    assert len(more_problems(recipe)) == 3


def test_our_recipe_is_fine() -> None:
    assert more_problems(GOOD) == []
```

## Hard

`my_plan.py`:

```python
def most_boxes(
    memory: int, each_box: int, connections: int, reserve: int, pool: int
) -> int:
    return min(memory // each_box, (connections - reserve) // pool)


if __name__ == "__main__":
    print(most_boxes(2_000, 150, 100, 10, 5))
```

1. **13.** The memory sets the limit: 2,000 ÷ 150 = 13. The connections would allow 18.
2. No. With 4 cores, more than about 4 boxes that calculate bring little. And if they wait, one or two are enough. A good beginning is 2: then one can stop, and the other one goes on.

Also think of a new version. For a short time, the old and the new boxes run together (lesson 80). So plan for twice as many.

## Quiz

1. It rarely changes. So Docker can take the finished layer with all the packages, although the code has changed.
2. Each line is a layer, and layers are only put on top of each other. The secret is still in the lower one.
3. The first one needs tools for installing. The second one is delivered, and has only what the app needs. So it is smaller, and there is less to attack.
4. Waiting needs no processor. Many threads can wait at the same time in one process.
5. Then Uvicorn is started directly, and gets the signal to stop itself.
