from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from .config import get_settings

cfg = get_settings()
sqlite = cfg.database_url.startswith("sqlite")
opts = {"check_same_thread": False} if sqlite else {}
eng = create_engine(
    cfg.database_url,
    connect_args=opts,
    pool_pre_ping=True,
    pool_size=5 if not sqlite else 5,
    max_overflow=10 if not sqlite else 0,
)
Session = sessionmaker(bind=eng, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = Session()
    try:
        yield db
    finally:
        db.close()
