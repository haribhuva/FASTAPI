"""Step 1: turn a book into JSON text and back again."""

import json

book = {"id": 1, "title": "Dune", "copies": 2, "on_loan": False, "review": None}

text = json.dumps(book)
print("Sent over the network:", text)
print("It is now:", type(text).__name__)

received = json.loads(text)
print("After reading it back:", received["title"], received["copies"])
print("Same as before?", received == book)
