"""
FastAPI application entrypoint.
"""

import os
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import Depends
from fastapi import FastAPI
from fastapi import HTTPException
from sqlalchemy.orm import Session

from src.app import db
from src.app.models import GitHubUser
from src.app.schemas import GitHubUserCreateRequest
from src.app.schemas import GitHubUserResponse
from src.app.schemas import GitHubUserUpdateRequest
from src.app.schemas import to_reactions
from src.app.schemas import to_user_response

load_dotenv()
logger = logging.getLogger(__name__)


def _database_url() -> str:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is not set. Configure it in environment or .env.")
    return database_url


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    database_url = _database_url()
    logger.info("Initializing database")
    db.init_database(database_url)
    logger.info("Database initialized")
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/")
async def root():
    """
    Heath check endpoint.
    """
    return {"status": "ok"}


@app.get("/users", response_model=list[GitHubUserResponse])
async def list_users(db_session: Session = Depends(db.get_db)) -> list[GitHubUserResponse]:
    users = db.list_users(db_session)
    logger.debug("Listed users", extra={"count": len(users)})
    return [to_user_response(user) for user in users]


@app.get("/users/{user_id}", response_model=GitHubUserResponse)
async def fetch_user(user_id: int, db_session: Session = Depends(db.get_db)) -> GitHubUserResponse:
    user = db.fetch_user(db_session, user_id)
    if user is None:
        logger.info("User not found", extra={"user_id": user_id})
        raise HTTPException(status_code=404, detail="User not found")
    return to_user_response(user)


@app.post("/users", response_model=GitHubUserResponse, status_code=201)
async def create_user(
    payload: GitHubUserCreateRequest,
    db_session: Session = Depends(db.get_db),
) -> GitHubUserResponse:
    user = GitHubUser(
        id=payload.id,
        login=payload.login,
        role=payload.role,
        last_reacted=payload.last_reacted,
        reactions=to_reactions(payload.reactions),
    )
    created = db.create_user(db_session, user)
    if not created:
        logger.info("User already exists", extra={"user_id": payload.id})
        raise HTTPException(status_code=409, detail="User already exists")
    logger.info("User created", extra={"user_id": payload.id})
    return to_user_response(user)


@app.put("/users/{user_id}", response_model=GitHubUserResponse)
async def update_user(
    user_id: int,
    payload: GitHubUserUpdateRequest,
    db_session: Session = Depends(db.get_db),
) -> GitHubUserResponse:
    updated_user = GitHubUser(
        id=user_id,
        login=payload.login,
        role=payload.role,
        last_reacted=payload.last_reacted,
        reactions=to_reactions(payload.reactions),
    )
    user = db.update_user(db_session, user_id, updated_user)
    if user is None:
        logger.info("User not found for update", extra={"user_id": user_id})
        raise HTTPException(status_code=404, detail="User not found")
    logger.info("User updated", extra={"user_id": user_id})
    return to_user_response(user)


@app.delete("/users/{user_id}", status_code=204)
async def delete_user(user_id: int, db_session: Session = Depends(db.get_db)) -> None:
    deleted = db.delete_user(db_session, user_id)
    if not deleted:
        logger.info("User not found for delete", extra={"user_id": user_id})
        raise HTTPException(status_code=404, detail="User not found")
    logger.info("User deleted", extra={"user_id": user_id})
