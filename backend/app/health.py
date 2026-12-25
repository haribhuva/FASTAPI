"""Two questions that a machine asks: are you alive, and may I send visitors?"""

from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.database import Db
from app.errors import NotReadyError

router = APIRouter(prefix="/health", tags=["health"])


class Health(BaseModel):
    status: str


@router.get("/live")
def live() -> Health:
    """The app itself answers. If not, only a restart helps.

    Never ask the database here. A restart of the app does not repair a database.
    """
    return Health(status="alive")


@router.get("/ready")
def ready(db: Db) -> Health:
    """The app can serve visitors. Without the database, the answer is a 503.

    Redis is not asked, because the app also works without it.
    """
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError as error:
        raise NotReadyError from error
    return Health(status="ready")
