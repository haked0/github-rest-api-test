"""
Database access for GitHub users.
"""

from datetime import datetime
import logging
from typing import Generator

from sqlalchemy import DateTime
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker

from src.app.models import GitHubUser

logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    pass


class GitHubUserRow(Base):
    __tablename__ = "github_users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    login: Mapped[str] = mapped_column(String, nullable=False)
    role: Mapped[str] = mapped_column(String, nullable=False)
    last_reacted: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    plus_one: Mapped[int] = mapped_column(Integer, nullable=False)
    minus_one: Mapped[int] = mapped_column(Integer, nullable=False)
    laugh: Mapped[int] = mapped_column(Integer, nullable=False)
    confused: Mapped[int] = mapped_column(Integer, nullable=False)
    heart: Mapped[int] = mapped_column(Integer, nullable=False)
    hooray: Mapped[int] = mapped_column(Integer, nullable=False)
    rocket: Mapped[int] = mapped_column(Integer, nullable=False)
    eyes: Mapped[int] = mapped_column(Integer, nullable=False)


engine = None
SessionLocal: sessionmaker | None = None


def _normalize_database_url(database_url: str) -> str:
    if database_url.startswith("postgresql://"):
        return database_url.replace("postgresql://", "postgresql+psycopg://", 1)
    return database_url


def _ensure_session_factory(database_url: str | None = None) -> sessionmaker:
    global engine
    global SessionLocal

    if SessionLocal is None:
        if database_url is None:
            raise RuntimeError("Database is not initialized. Call init_database first.")
        engine = create_engine(_normalize_database_url(database_url), future=True)
        SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
        logger.info("Database engine and session factory initialized")
    return SessionLocal


def _row_to_domain(row: GitHubUserRow) -> GitHubUser:
    return GitHubUser.from_db_dict(
        {
            "id": row.id,
            "login": row.login,
            "role": row.role,
            "last_reacted": row.last_reacted,
            "plus_one": row.plus_one,
            "minus_one": row.minus_one,
            "laugh": row.laugh,
            "confused": row.confused,
            "heart": row.heart,
            "hooray": row.hooray,
            "rocket": row.rocket,
            "eyes": row.eyes,
        }
    )


def init_database(database_url: str) -> None:
    _ensure_session_factory(database_url)
    if engine is None:
        raise RuntimeError("Database engine initialization failed.")
    Base.metadata.create_all(engine)
    logger.info("Database schema ensured")


def get_db() -> Generator[Session, None, None]:
    session_factory = _ensure_session_factory()
    db_session = session_factory()
    try:
        yield db_session
    finally:
        db_session.close()


def list_users(db_session: Session) -> list[GitHubUser]:
    rows = db_session.query(GitHubUserRow).order_by(GitHubUserRow.id).all()
    logger.debug("Fetched users", extra={"count": len(rows)})
    return [_row_to_domain(row) for row in rows]


def fetch_user(db_session: Session, user_id: int) -> GitHubUser | None:
    row = db_session.get(GitHubUserRow, user_id)
    if row is None:
        return None
    return _row_to_domain(row)


def create_user(db_session: Session, user: GitHubUser) -> bool:
    existing = db_session.get(GitHubUserRow, user.id)
    if existing is not None:
        logger.info("Create skipped: user already exists", extra={"user_id": user.id})
        return False

    db_session.add(
        GitHubUserRow(
            id=user.id,
            login=user.login,
            role=user.role.value,
            last_reacted=user.last_reacted,
            plus_one=user.reactions.plus_one,
            minus_one=user.reactions.minus_one,
            laugh=user.reactions.laugh,
            confused=user.reactions.confused,
            heart=user.reactions.heart,
            hooray=user.reactions.hooray,
            rocket=user.reactions.rocket,
            eyes=user.reactions.eyes,
        )
    )
    db_session.commit()
    logger.info("User persisted", extra={"user_id": user.id})
    return True


def update_user(db_session: Session, user_id: int, user: GitHubUser) -> GitHubUser | None:
    row = db_session.get(GitHubUserRow, user_id)
    if row is None:
        logger.info("Update skipped: user not found", extra={"user_id": user_id})
        return None

    row.login = user.login
    row.role = user.role.value
    row.last_reacted = user.last_reacted
    row.plus_one = user.reactions.plus_one
    row.minus_one = user.reactions.minus_one
    row.laugh = user.reactions.laugh
    row.confused = user.reactions.confused
    row.heart = user.reactions.heart
    row.hooray = user.reactions.hooray
    row.rocket = user.reactions.rocket
    row.eyes = user.reactions.eyes
    db_session.commit()
    logger.info("User record updated", extra={"user_id": user_id})
    return _row_to_domain(row)


def delete_user(db_session: Session, user_id: int) -> bool:
    row = db_session.get(GitHubUserRow, user_id)
    if row is None:
        logger.info("Delete skipped: user not found", extra={"user_id": user_id})
        return False
    db_session.delete(row)
    db_session.commit()
    logger.info("User record deleted", extra={"user_id": user_id})
    return True
