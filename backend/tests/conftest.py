"""
Shared test fixtures.

Every test gets a fresh in-memory SQLite database and a temporary uploads folder,
so tests never touch the real database.db or uploads/.
"""

import os

# Must be set before the app is imported: config is read at import time.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["CORS_ORIGINS"] = "http://localhost:3000"
os.environ["SECRET_KEY"] = "test-secret-key-that-is-at-least-32-characters-long"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import upload_utils
from app.database import Base, get_db
from app.main import app
from app.models import User

PASSWORD = "correct-horse-battery"


@pytest.fixture
def db_session():
    # StaticPool keeps one connection open, so the in-memory DB survives across sessions
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture
def client(db_session, tmp_path, monkeypatch):
    def override_get_db():
        yield db_session

    monkeypatch.setattr(upload_utils, "PROFILE_PICTURES_DIR", tmp_path / "profile_pictures")
    monkeypatch.setattr(upload_utils, "POST_IMAGES_DIR", tmp_path / "post_images")
    (tmp_path / "profile_pictures").mkdir()
    (tmp_path / "post_images").mkdir()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def make_user(client, db_session):
    """
    Create a user through the API and log them in.
    Returns a dict with the user's fields plus `headers` for authenticated requests.
    """

    def _make(username: str, admin: bool = False) -> dict:
        r = client.post(
            "/api/users/",
            json={
                "username": username,
                "email": f"{username}@example.com",
                "full_name": username.title(),
                "password": PASSWORD,
            },
        )
        assert r.status_code == 201, r.text
        user = r.json()

        if admin:
            db_session.query(User).filter(User.id == user["id"]).update({"is_admin": True})
            db_session.commit()
            user["is_admin"] = True

        r = client.post("/api/users/login", json={"username": username, "password": PASSWORD})
        assert r.status_code == 200, r.text
        user["headers"] = {"Authorization": f"Bearer {r.json()['access_token']}"}
        return user

    return _make


@pytest.fixture
def alice(make_user):
    return make_user("alice")


@pytest.fixture
def bob(make_user):
    return make_user("bob")


@pytest.fixture
def admin(make_user):
    return make_user("admin", admin=True)


@pytest.fixture
def make_post(client):
    def _make(author: dict, content: str = "hello world") -> dict:
        r = client.post("/api/posts/", json={"content": content}, headers=author["headers"])
        assert r.status_code == 201, r.text
        return r.json()

    return _make
