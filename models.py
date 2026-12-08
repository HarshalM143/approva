from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .db import Base


def now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    pwd: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default="requester")
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    made: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class Req(Base):
    __tablename__ = "reqs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(160))
    kind: Mapped[str] = mapped_column(String(30))
    amount: Mapped[float] = mapped_column(Float, default=0)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    status: Mapped[str] = mapped_column(String(20), default="pending", index=True)
    step: Mapped[int] = mapped_column(Integer, default=0)
    made: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    owner: Mapped[User] = relationship()
    hops: Mapped[list["Hop"]] = relationship(back_populates="req", cascade="all, delete-orphan", order_by="Hop.pos")
    logs: Mapped[list["Log"]] = relationship(back_populates="req", cascade="all, delete-orphan", order_by="Log.id")


class Hop(Base):
    __tablename__ = "hops"
    __table_args__ = (UniqueConstraint("req_id", "pos"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    req_id: Mapped[int] = mapped_column(ForeignKey("reqs.id", ondelete="CASCADE"), index=True)
    pos: Mapped[int] = mapped_column(Integer)
    who_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    req: Mapped[Req] = relationship(back_populates="hops")
    who: Mapped[User] = relationship()


class Log(Base):
    __tablename__ = "logs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    req_id: Mapped[int] = mapped_column(ForeignKey("reqs.id", ondelete="CASCADE"), index=True)
    actor_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    action: Mapped[str] = mapped_column(String(20))
    note: Mapped[str] = mapped_column(Text, default="")
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    req: Mapped[Req] = relationship(back_populates="logs")
    actor: Mapped[User] = relationship()
