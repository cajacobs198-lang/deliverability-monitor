from datetime import datetime
from sqlalchemy import String, DateTime, Integer, Float, JSON, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from .config import settings


class Base(DeclarativeBase):
    pass


class Run(Base):
    __tablename__ = "runs"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class SeedSend(Base):
    __tablename__ = "seed_sends"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[str] = mapped_column(String(64), index=True)
    esp: Mapped[str] = mapped_column(String(32))
    sending_domain: Mapped[str] = mapped_column(String(128))
    mailbox: Mapped[str] = mapped_column(String(128))
    subject_tag: Mapped[str] = mapped_column(String(256))
    sent_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Placement(Base):
    __tablename__ = "placements"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[str] = mapped_column(String(64), index=True)
    esp: Mapped[str] = mapped_column(String(32))
    sending_domain: Mapped[str] = mapped_column(String(128))
    mailbox: Mapped[str] = mapped_column(String(128))
    placement: Mapped[str] = mapped_column(String(32))  # inbox|spam|promotions|missing|other
    observed_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


_engine = None
_Session = None


def session_factory():
    global _engine, _Session
    if _engine is None:
        _engine = create_engine(settings().database_url, future=True)
        Base.metadata.create_all(_engine)
        _Session = sessionmaker(_engine, expire_on_commit=False)
    return _Session
