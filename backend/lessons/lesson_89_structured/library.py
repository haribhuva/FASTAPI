"""What models really answer if you only ask nicely for JSON."""

GOOD = '{"kind": "novel", "from_age": 12, "keywords": ["desert", "spice"]}'

# Collected from typical mistakes. Your model makes some of them, on some days.
ANSWERS = [
    GOOD,
    f"Sure! Here is the card you asked for:\n{GOOD}",
    f"```json\n{GOOD}\n```",
    "{'kind': 'novel', 'from_age': 12, 'keywords': ['desert']}",
    '{"kind": "novel", "from_age": 12, "keywords": ["desert", "spi',
    '{"kind": "science fiction", "from_age": 12, "keywords": ["desert"]}',
    '{"kind": "novel", "from_age": "twelve", "keywords": ["desert"]}',
    '{"kind": "novel", "from_age": 120, "keywords": ["desert"]}',
    '{"kind": "novel", "age": 12, "keywords": ["desert"]}',
    '{"kind": "novel", "from_age": 12, "keywords": "desert, spice"}',
]
