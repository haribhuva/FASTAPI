"""An app that gives out tokens with scopes. The rule for them comes from outside."""

from collections.abc import Callable
from typing import Annotated

import jwt
from fastapi import Depends, FastAPI, HTTPException, Security
from fastapi.security import (
    OAuth2PasswordBearer,
    OAuth2PasswordRequestForm,
    SecurityScopes,
)

from lessons.lesson_57_roles_scopes.library import (
    KEY,
    PASSWORDS,
    SCOPES,
    hasher,
    make_token,
    new_roles,
)

get_token = OAuth2PasswordBearer(tokenUrl="token", scopes=SCOPES)
GrantRule = Callable[[str, list[str]], list[str]]
CheckRule = Callable[[str, set[str]], set[str]]


def make_app(grant: GrantRule, still_allowed: CheckRule) -> FastAPI:
    """grant: which scopes does the token get? still_allowed: which ones count now?"""
    app = FastAPI()
    app.state.roles = new_roles()

    @app.post("/token")
    def log_in(form: Annotated[OAuth2PasswordRequestForm, Depends()]) -> dict[str, str]:
        stored = PASSWORDS.get(form.username)
        if stored is None or not hasher.verify(form.password, stored):
            raise HTTPException(401, "The name or the password is wrong")
        scopes = grant(app.state.roles[form.username], form.scopes)
        token = make_token(form.username, scopes)
        return {
            "access_token": token,
            "token_type": "bearer",
            "scope": " ".join(scopes),
        }

    def get_name(
        needed: SecurityScopes, token: Annotated[str, Depends(get_token)]
    ) -> str:
        refused = {"WWW-Authenticate": f'Bearer scope="{needed.scope_str}"'}
        try:
            claims = jwt.decode(
                token, KEY, algorithms=["HS256"], options={"require": ["exp", "sub"]}
            )
        except jwt.InvalidTokenError as error:
            raise HTTPException(401, "Please log in", refused) from error
        name = claims["sub"]
        role = app.state.roles.get(name)
        if role is None:  # This person does not exist any more.
            raise HTTPException(401, "Please log in", refused)
        scopes = set(claims["scope"].split())
        # a <= b between sets asks: is everything from a also in b?
        if not set(needed.scopes) <= still_allowed(role, scopes):
            raise HTTPException(403, "This token may not do that", refused)
        return name

    @app.get("/me")
    def show_me(name: Annotated[str, Security(get_name)]) -> str:
        return name

    @app.get("/loans")
    def all_loans(
        name: Annotated[str, Security(get_name, scopes=["loans:read"])],
    ) -> str:
        return "all loans"

    @app.delete("/books/{book_id}", status_code=204)
    def remove_book(
        book_id: int, name: Annotated[str, Security(get_name, scopes=["books:write"])]
    ) -> None:
        pass

    return app
