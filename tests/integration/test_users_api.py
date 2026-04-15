import os
import sys
from pathlib import Path

import pytest
from psycopg import connect
from psycopg import OperationalError

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def _database_url() -> str:
    database_url = os.getenv("DATABASE_URL_TEST")
    if not database_url:
        pytest.skip("DATABASE_URL_TEST is not set for integration tests")
    return database_url


def _psycopg_database_url(database_url: str) -> str:
    if database_url.startswith("postgresql+psycopg://"):
        return database_url.replace("postgresql+psycopg://", "postgresql://", 1)
    return database_url


def _ensure_database_available(database_url: str) -> None:
    try:
        with connect(_psycopg_database_url(database_url)):
            return
    except OperationalError as exc:
        pytest.skip(f"PostgreSQL is not reachable for integration tests: {exc}")


def _cleanup_test_users(database_url: str) -> None:
    with connect(_psycopg_database_url(database_url)) as connection:
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM github_users WHERE id BETWEEN 9000 AND 9999")


@pytest.fixture(autouse=True)
def cleanup_between_tests() -> None:
    database_url = _database_url()
    _ensure_database_available(database_url)
    _cleanup_test_users(database_url)
    yield
    _cleanup_test_users(database_url)


@pytest.mark.integration
def _create_payload(user_id: int = 9001) -> dict:
    return {
        "id": user_id,
        "login": "integration-user",
        "role": "internal",
        "last_reacted": "2026-04-15T12:00:00Z",
        "reactions": {
            "plus_one": 1,
            "minus_one": 0,
            "laugh": 2,
            "confused": 0,
            "heart": 3,
            "hooray": 4,
            "rocket": 5,
            "eyes": 6,
        },
    }


def _update_payload() -> dict:
    return {
        "login": "integration-user-updated",
        "role": "admin",
        "last_reacted": "2026-04-15T12:05:00Z",
        "reactions": {
            "plus_one": 10,
            "minus_one": 1,
            "laugh": 2,
            "confused": 3,
            "heart": 4,
            "hooray": 5,
            "rocket": 6,
            "eyes": 7,
        },
    }


@pytest.mark.integration
def test_success_create_user(client) -> None:
    create_response = client.post("/users", json=_create_payload())
    assert create_response.status_code == 201
    assert create_response.json()["id"] == 9001


@pytest.mark.integration
def test_fail_create_user_when_already_exists(client) -> None:
    payload = _create_payload()
    first_create_response = client.post("/users", json=payload)
    assert first_create_response.status_code == 201

    duplicate_create_response = client.post("/users", json=payload)
    assert duplicate_create_response.status_code == 409


@pytest.mark.integration
def test_success_list_users_includes_created_user(client) -> None:
    client.post("/users", json=_create_payload())

    list_response = client.get("/users")
    assert list_response.status_code == 200
    assert any(user["id"] == 9001 for user in list_response.json())


@pytest.mark.integration
def test_success_fetch_user_by_id(client) -> None:
    client.post("/users", json=_create_payload())

    fetch_response = client.get("/users/9001")
    assert fetch_response.status_code == 200
    assert fetch_response.json()["login"] == "integration-user"


@pytest.mark.integration
def test_fail_fetch_user_when_not_found(client) -> None:
    fetch_missing_response = client.get("/users/9999")
    assert fetch_missing_response.status_code == 404


@pytest.mark.integration
def test_success_update_user(client) -> None:
    client.post("/users", json=_create_payload())
    update_response = client.put("/users/9001", json=_update_payload())

    assert update_response.status_code == 200
    assert update_response.json()["login"] == "integration-user-updated"
    assert update_response.json()["role"] == "admin"


@pytest.mark.integration
def test_fail_update_user_when_not_found(client) -> None:
    update_response = client.put("/users/9999", json=_update_payload())
    assert update_response.status_code == 404


@pytest.mark.integration
def test_success_delete_user(client) -> None:
    client.post("/users", json=_create_payload())
    delete_response = client.delete("/users/9001")

    assert delete_response.status_code == 204
    fetch_missing_response = client.get("/users/9001")
    assert fetch_missing_response.status_code == 404


@pytest.mark.integration
def test_fail_delete_user_when_not_found(client) -> None:
    delete_response = client.delete("/users/9999")
    assert delete_response.status_code == 404
