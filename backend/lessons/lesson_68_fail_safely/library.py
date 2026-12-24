"""Accounts with money for late books, and a service that can be out of order."""

from sqlalchemy import CheckConstraint, Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
from sqlalchemy.pool import StaticPool


class Base(DeclarativeBase):
    pass


class Member(Base):
    __tablename__ = "members"
    __table_args__ = (CheckConstraint("balance >= 0", name="no_debts"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    balance: Mapped[int]
    fine: Mapped[int]


def filled() -> Engine:
    engine = create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(Member(name="Asha", balance=10, fine=4))
        session.commit()
    return engine


class DoorService:
    """Another program. It knows who may enter the archive with the old books."""

    def __init__(self) -> None:
        self.works = True
        self.allowed = {"libby"}

    def may_enter(self, name: str) -> bool:
        if not self.works:
            raise ConnectionError("no answer from 10.0.0.7:9000, user archive")
        return name in self.allowed


class Printer:
    """It prints the receipt. Sometimes there is no paper."""

    def __init__(self) -> None:
        self.has_paper = True

    def print_receipt(self, name: str) -> None:
        if not self.has_paper:
            raise OSError("no paper in /dev/usb/lp0")
