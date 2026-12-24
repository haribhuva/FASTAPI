"""Step 3: closed by default, and the messenger goes only to known places."""

import ipaddress
import socket
import time
from collections.abc import Callable
from typing import Annotated
from urllib.parse import urlsplit

import httpx2
from fastapi import APIRouter, Depends, FastAPI, HTTPException
from fastapi.testclient import TestClient

from lessons.lesson_59_access_ssrf.library import get_librarian, get_name, inner_server
from lessons.lesson_59_access_ssrf.step1_works import picture_shop

PICTURE_HOSTS = {"covers.example"}
MOST_BYTES = 2_000_000
LONGEST_VISIT = 10  # seconds
PROBLEMS = (OSError, httpx2.HTTPError, httpx2.InvalidURL)
FindAddresses = Callable[[str], list[str]]


class ForbiddenAddressError(ValueError):
    pass


def find_addresses(host: str) -> list[str]:
    """Ask the DNS, the telephone book of the internet."""
    return [entry[4][0] for entry in socket.getaddrinfo(host, 443)]


def check_address(address: str, find: FindAddresses = find_addresses) -> str:
    try:
        parts = urlsplit(address)
        port = parts.port
    except ValueError as error:
        raise ForbiddenAddressError(address) from error
    known = parts.scheme == "https" and parts.hostname in PICTURE_HOSTS
    if not known or port is not None or parts.username is not None:
        raise ForbiddenAddressError(address)
    # Even a known name must not lead into our own network.
    found = [ipaddress.ip_address(place) for place in find(parts.hostname)]
    if not found or not all(place.is_global for place in found):
        raise ForbiddenAddressError(address)
    return address


def fetch_picture(
    address: str,
    transport: httpx2.BaseTransport | None = None,
    find: FindAddresses = find_addresses,
) -> bytes:
    check_address(address, find)
    client = httpx2.Client(transport=transport, timeout=5, follow_redirects=False)
    with client, client.stream("GET", address) as response:
        if response.status_code != 200:
            raise ForbiddenAddressError(address)
        content = bytearray()
        end = time.monotonic() + LONGEST_VISIT
        for piece in response.iter_bytes():
            content += piece
            if len(content) > MOST_BYTES or time.monotonic() > end:
                raise ForbiddenAddressError(address)
        return bytes(content)


# Everything in this router is only for librarians, also what we add next year.
office = APIRouter(prefix="/members", dependencies=[Depends(get_librarian)])


@office.get("")
def list_members() -> list[str]:
    return ["asha", "ben"]


@office.get("/export")
def export_members() -> str:
    return "asha@example.com, ben@example.com"


app = FastAPI()
app.include_router(office)


@app.post("/covers")
def add_cover(address: str, name: Annotated[str, Depends(get_name)]) -> str:
    try:
        return fetch_picture(address).decode(errors="replace")
    except (ForbiddenAddressError, *PROBLEMS) as error:
        raise HTTPException(422, "We cannot use this address") from error


if __name__ == "__main__":
    client = TestClient(app)
    print("export without a login:", client.get("/members/export").status_code)
    with inner_server() as address:
        answer = client.post(
            "/covers", params={"address": address}, headers={"X-Name": "asha"}
        )
        print("a 'picture' for Asha: ", answer.status_code, answer.text)
    shop = httpx2.MockTransport(picture_shop)
    good = "https://covers.example/dune.png"
    print("a real picture:", fetch_picture(good, shop, find=lambda host: ["1.1.1.1"]))
