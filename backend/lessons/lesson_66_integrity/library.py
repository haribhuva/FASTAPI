"""The key that we share with the partner library, and the books in a parcel."""

import secrets

BOOKS = [{"title": "Dune", "copies": 2}, {"title": "Emma", "copies": 1}]

# In real life, both sides have the same key in their settings.
KEY = secrets.token_bytes(32)
