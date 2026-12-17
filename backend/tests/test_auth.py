"""
Sign-up, login, and token handling through the API
"""

import time

import jwt

from app.config import settings
from app.models import User
from tests.conftest import PASSWORD


def signup(client, username="carol", password=PASSWORD, **extra):
    return client.post(
        "/api/users/",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "full_name": "Carol",
            "password": password,
            **extra,
        },
    )


def test_signup_stores_hash_not_password(client, db_session):
    r = signup(client)
    assert r.status_code == 201
    stored = db_session.query(User).filter(User.username == "carol").one()
    assert stored.hashed_password.startswith("$argon2id$")
    assert PASSWORD not in stored.hashed_password


def test_signup_rejects_short_password(client):
    assert signup(client, password="short").status_code == 422


def test_signup_rejects_missing_password(client):
    r = client.post(
        "/api/users/",
        json={"username": "carol", "email": "carol@example.com", "full_name": "Carol"},
    )
    assert r.status_code == 422


def test_signup_cannot_grant_admin(client):
    r = signup(client, is_admin=True)
    assert r.status_code == 201
    assert r.json()["is_admin"] is False


def test_signup_rejects_duplicate_username_and_email(client):
    assert signup(client).status_code == 201
    assert signup(client).status_code == 400
    r = client.post(
        "/api/users/",
        json={"username": "other", "email": "carol@example.com", "full_name": "X", "password": PASSWORD},
    )
    assert r.status_code == 400


def test_login_returns_token_and_user(client, alice):
    r = client.post("/api/users/login", json={"username": "alice", "password": PASSWORD})
    assert r.status_code == 200
    body = r.json()
    assert body["token_type"] == "bearer"
    assert body["user"]["id"] == alice["id"]
    assert "hashed_password" not in r.text


def test_login_wrong_password(client, alice):
    r = client.post("/api/users/login", json={"username": "alice", "password": "wrong-password"})
    assert r.status_code == 401
    assert r.json()["detail"] == "Invalid username or password"


def test_login_unknown_user_gives_same_error(client):
    r = client.post("/api/users/login", json={"username": "nobody", "password": "wrong-password"})
    assert r.status_code == 401
    assert r.json()["detail"] == "Invalid username or password"


def test_me_requires_token(client):
    assert client.get("/api/users/me").status_code == 401


def test_me_returns_logged_in_user(client, alice):
    r = client.get("/api/users/me", headers=alice["headers"])
    assert r.status_code == 200
    assert r.json()["username"] == "alice"


def test_invalid_tokens_are_rejected(client, alice):
    now = int(time.time())
    bad_tokens = [
        "garbage",
        jwt.encode({"sub": str(alice["id"]), "iat": now, "exp": now + 60}, "y" * 64, algorithm="HS256"),
        jwt.encode({"sub": str(alice["id"]), "iat": now, "exp": now + 60}, None, algorithm="none"),
        jwt.encode({"sub": str(alice["id"]), "iat": now - 120, "exp": now - 60},
                   settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM),
    ]
    for token in bad_tokens:
        r = client.get("/api/users/me", headers={"Authorization": f"Bearer {token}"})
        assert r.status_code == 401, token


def test_token_for_deleted_user_is_rejected(client, alice):
    assert client.delete(f"/api/users/{alice['id']}", headers=alice["headers"]).status_code == 204
    assert client.get("/api/users/me", headers=alice["headers"]).status_code == 401
