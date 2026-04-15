"""
API schemas and mapping helpers.
"""

import datetime

from pydantic import BaseModel

from src.app.models import GitHubReactions
from src.app.models import GitHubUser
from src.app.models import GitHubUserRole


class GitHubReactionsRequest(BaseModel):
    plus_one: int
    minus_one: int
    laugh: int
    confused: int
    heart: int
    hooray: int
    rocket: int
    eyes: int


class GitHubUserCreateRequest(BaseModel):
    id: int
    login: str
    role: GitHubUserRole
    last_reacted: datetime.datetime
    reactions: GitHubReactionsRequest


class GitHubUserUpdateRequest(BaseModel):
    login: str
    role: GitHubUserRole
    last_reacted: datetime.datetime
    reactions: GitHubReactionsRequest


class GitHubUserResponse(BaseModel):
    id: int
    login: str
    role: GitHubUserRole
    last_reacted: datetime.datetime
    reactions: GitHubReactionsRequest


def to_reactions(payload: GitHubReactionsRequest) -> GitHubReactions:
    return GitHubReactions(**payload.model_dump())


def to_user_response(user: GitHubUser) -> GitHubUserResponse:
    return GitHubUserResponse(
        id=user.id,
        login=user.login,
        role=user.role,
        last_reacted=user.last_reacted,
        reactions=GitHubReactionsRequest(**user.reactions.to_db_dict()),
    )
