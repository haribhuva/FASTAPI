"""Send four files to the app that is running on this computer.

You only need to run this file. You do not need to understand each line.
"""

from urllib.error import HTTPError
from urllib.request import Request, urlopen

ADDRESS = "http://127.0.0.1:8000/covers"
PICTURE = b"\x89PNG\r\n\x1a\n" + b"a very small picture"

FILES = {
    "a good picture": ("dune.png", PICTURE),
    "a program with a picture's name": ("dune.png", b"#!/bin/sh\necho hello"),
    "a name that leaves the folder": ("../settings.txt", PICTURE),
    "a file of 20 MB": ("large.png", PICTURE + b"x" * 20_000_000),
}


def send(name: str, content: bytes) -> str:
    """Build the body as a browser does, and return the status and the answer."""
    line = b"--the-border"
    header = f'Content-Disposition: form-data; name="cover"; filename="{name}"'
    body = line + b"\r\n" + header.encode() + b"\r\nContent-Type: image/png\r\n\r\n"
    body += content + b"\r\n" + line + b"--\r\n"
    headers = {"Content-Type": "multipart/form-data; boundary=the-border"}
    try:
        with urlopen(Request(ADDRESS, body, headers), timeout=30) as response:
            return f"{response.status} {response.read().decode()}"
    except HTTPError as error:
        return f"{error.code} {error.read().decode()}"
    except OSError:
        # The server may close the door while we are still sending.
        return "the server stopped listening"


if __name__ == "__main__":
    for title, (name, content) in FILES.items():
        print(f"{title}: {send(name, content)}")
