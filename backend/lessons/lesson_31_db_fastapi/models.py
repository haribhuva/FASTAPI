"""One table, and the Pydantic models for its door."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Book(Base):
    """What stands on the shelf (SQLAlchemy)."""

    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(unique=True)
    copies: Mapped[int] = mapped_column(default=1)


class NewBook(BaseModel):
    """What a visitor may send (Pydantic)."""

    title: Annotated[str, Field(min_length=1, max_length=200)]
    copies: Annotated[int, Field(ge=1, le=1_000)] = 1


class PublicBook(BaseModel):
    """What a visitor gets back (Pydantic)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    copies: int
