"""
Application models.
"""

import datetime
import enum

from dataclasses import dataclass


REACTIONS_DB_FIELDS = (
    "plus_one",
    "minus_one",
    "laugh",
    "confused",
    "heart",
    "hooray",
    "rocket",
    "eyes",
)


@dataclass
class GitHubReactions:
    """
    GitHub reactions counter.

    https://docs.github.com/en/rest/reactions/reactions?apiVersion=2022-11-28
    """

    plus_one: int
    minus_one: int
    laugh: int
    confused: int
    heart: int
    hooray: int
    rocket: int
    eyes: int

    def to_db_dict(self) -> dict[str, int]:
        """
        Convert reactions payload into DB-friendly flat dictionary.
        """
        return {field_name: getattr(self, field_name) for field_name in REACTIONS_DB_FIELDS}

    @classmethod
    def from_db_dict(cls, data: dict[str, int]) -> "GitHubReactions":
        """
        Build reactions payload from DB row fields.
        """
        return cls(**{field_name: int(data[field_name]) for field_name in REACTIONS_DB_FIELDS})


class GitHubUserRole(enum.Enum):
    internal = "internal"
    external = "external"
    admin = "admin"


@dataclass
class GitHubUser:
    """
    GitHub user stats.
    """

    id: int
    login: str
    role: GitHubUserRole
    last_reacted: datetime.datetime
    reactions: GitHubReactions

    def to_db_dict(self) -> dict[str, str | int]:
        """
        Convert user payload into DB-friendly flat dictionary.
        """
        return {
            "id": self.id,
            "login": self.login,
            "role": self.role.value,
            "last_reacted": self.last_reacted.isoformat(),
            **self.reactions.to_db_dict(),
        }

    @classmethod
    def from_db_dict(cls, data: dict[str, str | int]) -> "GitHubUser":
        """
        Build user payload from DB row fields.
        """
        return cls(
            id=int(data["id"]),
            login=str(data["login"]),
            role=GitHubUserRole(str(data["role"])),
            last_reacted=datetime.datetime.fromisoformat(str(data["last_reacted"])),
            reactions=GitHubReactions.from_db_dict(
                {field_name: int(data[field_name]) for field_name in REACTIONS_DB_FIELDS}
            ),
        )
