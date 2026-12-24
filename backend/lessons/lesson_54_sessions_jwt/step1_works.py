"""Step 1: the same login, remembered in two ways."""

import jwt

from lessons.lesson_54_sessions_jwt.library import KEY, NAMES, Sessions, make_jwt

if __name__ == "__main__":
    sessions = Sessions()
    token = sessions.start(member_id=1)
    print("session token:", token)
    print("  the list says:", NAMES[sessions.who(token)])

    signed = make_jwt(member_id=1)
    print("JWT:", signed)
    claims = jwt.decode(signed, KEY, algorithms=["HS256"])
    print("  the paper says:", NAMES[int(claims["sub"])])
