import os
from datetime import date

from sqlalchemy import ForeignKey, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

URL = os.getenv("DATABASE_URL", "sqlite:///./ledger.db")
engine = create_engine(URL, connect_args={"check_same_thread": False} if URL.startswith("sqlite") else {})
Session = sessionmaker(engine)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    token_hash: Mapped[str | None] = mapped_column(index=True)


class Item(Base):
    """All money columns are integer cents."""
    __tablename__ = "items"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    name: Mapped[str]
    category: Mapped[str]
    source: Mapped[str]
    cost: Mapped[int]
    acquired: Mapped[date]
    status: Mapped[str] = mapped_column(default="bought")
    photo: Mapped[str | None]
    sale: Mapped["Sale | None"] = relationship(cascade="all, delete-orphan", lazy="joined")


class Sale(Base):
    __tablename__ = "sales"
    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), unique=True)
    platform: Mapped[str]
    price: Mapped[int]
    fees: Mapped[int]
    shipping_charged: Mapped[int]
    shipping_paid: Mapped[int]
    supplies: Mapped[int]
    sold: Mapped[date]
