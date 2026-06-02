import os
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String, Text, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./conspiracies.db")

_engine_args = (
    {"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)
engine = create_engine(DATABASE_URL, connect_args=_engine_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def _utcnow():
    return datetime.now(timezone.utc)


class Conspiracy(Base):
    __tablename__ = "conspiracies"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    theory = Column(Text)
    category = Column(String, index=True)
    confidence = Column(Float, default=0.5)
    keywords = Column(String)
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    conspiracy_id = Column(Integer, index=True)
    prediction = Column(Text)
    target_date = Column(String)
    outcome = Column(String, nullable=True)
    accuracy_score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=_utcnow)
    resolved_at = Column(DateTime, nullable=True)


class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(Integer, primary_key=True, index=True)
    conspiracy_id = Column(Integer, index=True)
    source = Column(String)
    description = Column(Text)
    strength = Column(Float, default=0.5)
    created_at = Column(DateTime, default=_utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
