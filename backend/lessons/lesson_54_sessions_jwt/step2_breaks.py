"""Step 2: DO NOT USE IN PRODUCTION. Papers that can be forged, or never expire."""

import base64
import json
import warnings

import jwt

from lessons.lesson_54_sessions_jwt.library import KEY, NAMES, Sessions, make_jwt

COMMON_KEYS = ["password", "key", "changeme", "secret", "library"]


def pack(value: dict[str, str]) -> str:
    return base64.urlsafe_b64encode(json.dumps(value).encode()).decode()


def read(paper: str) -> dict[str, str]:
    """Anybody can do this. No key is needed."""
    return json.loads(base64.urlsafe_b64decode(paper))


def read_jwt_without_key(token: str) -> dict[str, str]:
    return jwt.decode(token, options={"verify_signature": False})


def guess_key(token: str) -> str | None:
    """Try some popular keys. All of this happens on the attacker's computer."""
    for key in COMMON_KEYS:
        try:
            jwt.decode(token, key, algorithms=["HS256"])
        except jwt.InvalidSignatureError:
            continue
        return key
    return None


if __name__ == "__main__":
    warnings.simplefilter("ignore")  # PyJWT warns that our key is too short
    paper = pack({"member": "1"})
    print("home-made paper:", paper)
    forged = pack(read(paper) | {"member": "2"})
    print("  changed by Asha, the app now sees:", NAMES[int(read(forged)["member"])])

    weak = make_jwt(1, key="changeme")
    print("a JWT is not secret:", read_jwt_without_key(weak)["sub"])
    key = guess_key(weak)
    print("  guessed key:", key)
    claims = jwt.decode(make_jwt(2, key=key), "changeme", algorithms=["HS256"])
    print("  Asha signs a new paper. The app sees:", NAMES[int(claims["sub"])])

    sessions = Sessions()
    session, signed = sessions.start(1), make_jwt(1)
    sessions.end(session)
    print("after logout, the session belongs to:", sessions.who(session))
    claims = jwt.decode(signed, KEY, algorithms=["HS256"])
    print("after logout, the JWT still says:", claims["sub"])
