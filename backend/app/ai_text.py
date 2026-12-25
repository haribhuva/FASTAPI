"""Texts on their way into the model, and out of it (lessons 97 and 98)."""

import re
from collections.abc import Iterable, Iterator
from html import escape

# http://..., //example.com, [text](address), www.example.com and example.com/page
LINK = re.compile(r"//\w|\]\(|www\.|\w\.[a-z]{2,}/", re.IGNORECASE)
WORD = re.compile(r"\S+")
NO_LINK = "(link removed)"


def as_data(tag: str, text: str, **facts: object) -> str:
    """Put a text into a labelled box. < becomes &lt;, so it cannot leave the box."""
    label = "".join(f' {name}="{escape(str(fact))}"' for name, fact in facts.items())
    return f"<{tag}{label}>\n{escape(text, quote=False)}\n</{tag}>"


def without_links(text: str) -> str:
    """The model may show no links. Nobody has checked where they lead."""
    # Word by word. One pattern for everything needed seconds for a very long word, and
    # meanwhile nobody else was served (lesson 101).
    return WORD.sub(lambda word: NO_LINK if LINK.search(word[0]) else word[0], text)


def clean_pieces(pieces: Iterable[str]) -> Iterator[str]:
    """The same for a stream. A link may be cut into pieces, so wait for whole words."""
    rest = ""
    for piece in pieces:
        rest += piece
        # Everything before the last space is whole.
        end = max(rest.rfind(" "), rest.rfind("\n"))
        if end > 0:
            yield without_links(rest[:end])
            rest = rest[end:]
    if rest:
        yield without_links(rest)
