import datetime
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.app.models import GitHubReactions
from src.app.models import GitHubUser
from src.app.models import GitHubUserRole
from src.app.schemas import GitHubReactionsRequest
from src.app.schemas import to_reactions
from src.app.schemas import to_user_response


def test_reactions_to_from_db_dict_roundtrip() -> None:
    reactions = GitHubReactions(
        plus_one=1,
        minus_one=2,
        laugh=3,
        confused=4,
        heart=5,
        hooray=6,
        rocket=7,
        eyes=8,
    )

    db_payload = reactions.to_db_dict()
    restored = GitHubReactions.from_db_dict(db_payload)

    assert restored == reactions


def test_user_to_from_db_dict_roundtrip() -> None:
    user = GitHubUser(
        id=42,
        login="octocat",
        role=GitHubUserRole.internal,
        last_reacted=datetime.datetime(2026, 4, 15, 10, 30, tzinfo=datetime.UTC),
        reactions=GitHubReactions(
            plus_one=1,
            minus_one=0,
            laugh=2,
            confused=0,
            heart=5,
            hooray=1,
            rocket=3,
            eyes=4,
        ),
    )

    db_payload = user.to_db_dict()
    restored = GitHubUser.from_db_dict(db_payload)

    assert restored == user


def test_schema_mappers_convert_between_request_and_domain_models() -> None:
    reactions_request = GitHubReactionsRequest(
        plus_one=9,
        minus_one=1,
        laugh=2,
        confused=3,
        heart=4,
        hooray=5,
        rocket=6,
        eyes=7,
    )
    reactions = to_reactions(reactions_request)

    assert reactions == GitHubReactions(
        plus_one=9,
        minus_one=1,
        laugh=2,
        confused=3,
        heart=4,
        hooray=5,
        rocket=6,
        eyes=7,
    )

    user = GitHubUser(
        id=100,
        login="user-100",
        role=GitHubUserRole.external,
        last_reacted=datetime.datetime(2026, 4, 15, 11, 0, tzinfo=datetime.UTC),
        reactions=reactions,
    )
    response = to_user_response(user)

    assert response.id == 100
    assert response.role == GitHubUserRole.external
    assert response.reactions.plus_one == 9


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
