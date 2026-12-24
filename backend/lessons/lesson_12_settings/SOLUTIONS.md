# Lesson 12: Solutions

## Easy

1. Secret setting.
2. Code. It never differs between computers.
3. Setting. It may differ, but knowing it does no harm.
4. Secret setting. Somebody else could spend your money with it.
5. Setting.

## Medium

```python
from typing import Annotated, Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="FEES_", hide_input_in_errors=True)

    fee_per_day: Annotated[int, Field(ge=1, le=100)] = 5
    currency: Literal["EUR", "INR"] = "EUR"
    bank_key: Annotated[SecretStr, Field(min_length=20)]


if __name__ == "__main__":
    print(Settings())
```

```bash
uv run python lessons/lesson_12_settings/my_settings.py
FEES_BANK_KEY=not-a-real-key-1234567890 uv run python lessons/lesson_12_settings/my_settings.py
FEES_BANK_KEY=not-a-real-key-1234567890 FEES_FEE_PER_DAY=0 uv run python lessons/lesson_12_settings/my_settings.py
```

The first says `Field required`. The second prints the settings with a hidden key. The third says
`Input should be greater than or equal to 1`.

Without `if __name__ == "__main__":`, the tests below would fail, because importing the file would create the settings before
any key was set.

## Hard

```python
import pytest
from pydantic import ValidationError

from lessons.lesson_12_settings.my_settings import Settings


def test_the_normal_fee_is_five(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("FEES_FEE_PER_DAY", raising=False)
    monkeypatch.setenv("FEES_BANK_KEY", "not-a-real-key-1234567890")
    assert Settings().fee_per_day == 5


def test_a_missing_key_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("FEES_BANK_KEY", raising=False)
    with pytest.raises(ValidationError):
        Settings()


def test_a_short_key_is_not_shown(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("FEES_BANK_KEY", "short-key")
    with pytest.raises(ValidationError) as caught:
        Settings()
    assert "short-key" not in str(caught.value)
```

Remove `hide_input_in_errors=True`, and the third test fails. That proves the test really guards something.

## Quiz

1. It is text. Any text that is not empty counts as true, even `"False"`.
2. `.env.example`. It holds only names and harmless values. `.env` holds the real ones.
3. The name is misspelled. The terminal holds many names for other programs, so unknown names there are ignored.
4. Stop the app and start it again. It read the settings once, at the start.
5. No. Git still has the old commit. Change the key at the service that gave it to you.
