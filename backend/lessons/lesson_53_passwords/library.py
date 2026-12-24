"""Members who log in, and a list of words that people like as passwords."""

from itertools import product

WORDS = ["dune", "library", "summer", "dragon", "sunshine", "football", "emma", "kim"]
ENDINGS = ["", "1", "12", "123", "1234", "2024", "2025", "2026", "!", "1!"]

PEOPLE = {
    "asha@example.com": "Summer2026!",
    "ben@example.com": "dragon123",
    "chitra@example.com": "dragon123",
    "dev@example.com": "seven quiet otters read novels",
}


def guesses() -> list[str]:
    """Build the passwords that an attacker tries first."""
    words = [form for word in WORDS for form in (word, word.title(), word.upper())]
    endings = [*ENDINGS, *(f"{ending}!" for ending in ENDINGS)]
    return [word + ending for word, ending in product(words, endings)]
