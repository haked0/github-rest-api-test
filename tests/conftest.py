import os
import sys
from pathlib import Path

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.app.app import app
from src.app.db import Base
from src.app.db import get_db

load_dotenv()


def _test_database_url() -> str:
    database_url = os.getenv("DATABASE_URL_TEST")
    if not database_url:
        pytest.skip("DATABASE_URL_TEST is not set for tests")
    return database_url


test_engine = None
TestingSessionLocal = None


def _ensure_testing_session_factory() -> sessionmaker:
    global test_engine
    global TestingSessionLocal

    if TestingSessionLocal is None:
        test_engine = create_engine(_test_database_url(), future=True)
        TestingSessionLocal = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)
    return TestingSessionLocal


@pytest.fixture(scope="session")
def prepare_test_database() -> None:
    os.environ["DATABASE_URL"] = _test_database_url()
    _ensure_testing_session_factory()
    if test_engine is None:
        raise RuntimeError("Test database engine initialization failed.")
    Base.metadata.create_all(bind=test_engine)
    yield


@pytest.fixture
def db_session(prepare_test_database):
    session_factory = _ensure_testing_session_factory()
    if test_engine is None:
        raise RuntimeError("Test database engine initialization failed.")
    connection = test_engine.connect()
    transaction = connection.begin()
    session = session_factory(bind=connection)

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()
