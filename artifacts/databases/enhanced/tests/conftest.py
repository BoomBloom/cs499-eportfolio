"""PyTest fixtures connecting to an isolated MongoDB test database with clean teardown."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from src.api import create_app
from src.config import Settings
from src.database import AnimalShelterRepository
from src.security import UserRepository
from src.seed import generate_aac_records


@pytest.fixture(scope="session")
def test_settings() -> Settings:
    return Settings(
        APP_ENV="test",
        MONGO_DB_NAME="aac_pytest_suite",
        MONGO_COLLECTION="animals",
        JWT_SECRET_KEY="pytest-super-secret-signing-key-32bytes!",
        JWT_EXPIRE_MINUTES=30,
    )


@pytest.fixture(scope="function")
def mongo_db(test_settings: Settings):
    client = MongoClient(
        test_settings.build_mongo_uri(),
        serverSelectionTimeoutMS=2000,
    )
    try:
        client.admin.command("ping")
    except PyMongoError as exc:
        pytest.skip(f"Local MongoDB instance unavailable: {exc}")

    client.drop_database(test_settings.MONGO_DB_NAME)
    db = client[test_settings.MONGO_DB_NAME]
    yield db
    client.drop_database(test_settings.MONGO_DB_NAME)
    client.close()


@pytest.fixture(scope="function")
def repo(test_settings: Settings, mongo_db) -> AnimalShelterRepository:
    return AnimalShelterRepository(settings=test_settings, database=mongo_db)


@pytest.fixture(scope="function")
def seeded_repo(repo: AnimalShelterRepository) -> AnimalShelterRepository:
    records = generate_aac_records(count=1500, seed=101)
    repo.collection.insert_many(records)
    return repo


@pytest.fixture(scope="function")
def api_client(test_settings: Settings, seeded_repo: AnimalShelterRepository) -> TestClient:
    user_repo = UserRepository(seeded_repo.database)
    app = create_app(repository=seeded_repo, user_repo=user_repo, settings=test_settings)
    return TestClient(app)
