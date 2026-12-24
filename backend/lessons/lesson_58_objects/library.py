"""Loans of several members, in a database that lives only in memory."""

from sqlalchemy import Engine, ForeignKey, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
from sqlalchemy.pool import StaticPool


class Base(DeclarativeBase):
    pass


class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    is_librarian: Mapped[bool] = mapped_column(default=False)


class Loan(Base):
    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(primary_key=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id"), index=True)
    title: Mapped[str]


def filled() -> Engine:
    engine = create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all(
            [
                Member(id=1, name="Asha"),
                Member(id=2, name="Ben"),
                Member(id=3, name="Libby", is_librarian=True),
            ]
        )
        session.flush()
        for number, title in enumerate(["Dune", "Divorce Law", "Emma", "Living Sober"]):
            session.add(Loan(member_id=number % 2 + 1, title=title))
        session.commit()
    return engine
