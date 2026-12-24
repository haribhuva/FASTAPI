"""Step 3: check a JWT completely, and log in with a session in a cookie."""

from typing import Annotated

import jwt
from fastapi import Cookie, Depends, FastAPI, HTTPException, Response
from fastapi.testclient import TestClient

from lessons.lesson_54_sessions_jwt.library import KEY, NAMES, Sessions, make_jwt


def who_signed(token: str, key: str = KEY) -> int | None:
    """Return the member, or None if anything at all is wrong with the paper."""
    try:
        claims = jwt.decode(
            token,
            key,
            algorithms=["HS256"],  # we choose, and not the paper
            issuer="smart-library",
            options={"require": ["exp", "iss", "sub"]},
        )
        return int(claims["sub"])
    except jwt.InvalidTokenError, ValueError:
        return None


app = FastAPI()
sessions = Sessions()
Token = Annotated[str | None, Cookie(alias="library_session")]


def get_current_member(token: Token = None) -> int:
    member_id = sessions.who(token) if token else None
    if member_id is None:
        raise HTTPException(401, "Please log in")
    return member_id


@app.post("/login/{member_id}", status_code=204)
def log_in(member_id: int, response: Response) -> None:
    """Only for this lesson: the password check of lesson 53 is missing here."""
    response.set_cookie(
        "library_session",
        sessions.start(member_id),
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=12 * 60 * 60,
    )


@app.post("/logout", status_code=204)
def log_out(response: Response, token: Token = None) -> None:
    if token:
        sessions.end(token)
    response.delete_cookie("library_session")


@app.get("/me")
def show_me(member_id: Annotated[int, Depends(get_current_member)]) -> str:
    return NAMES[member_id]


if __name__ == "__main__":
    print("good:   ", who_signed(make_jwt(1)))
    print("expired:", who_signed(make_jwt(1, minutes=-1)))
    print("forged: ", who_signed(make_jwt(1, key="x" * 64)))
    browser = TestClient(app, base_url="https://localhost")
    print("before the login:", browser.get("/me").status_code)
    print(browser.post("/login/1").headers["set-cookie"])
    print("after the login: ", browser.get("/me").json())
    browser.post("/logout")
    print("after the logout:", browser.get("/me").status_code)
