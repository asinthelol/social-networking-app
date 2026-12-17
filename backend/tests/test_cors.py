"""
CORS
"""

import pytest

from app.config import Settings

ALLOWED = "http://localhost:3000"


def preflight(client, origin, method="POST", headers="authorization,content-type"):
    return client.options(
        "/api/posts/",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": method,
            "Access-Control-Request-Headers": headers,
        },
    )


def test_preflight_from_allowed_origin(client):
    r = preflight(client, ALLOWED)
    assert r.status_code == 200
    assert r.headers["access-control-allow-origin"] == ALLOWED
    assert "authorization" in r.headers["access-control-allow-headers"].lower()


def test_preflight_from_other_origin_is_rejected(client):
    r = preflight(client, "https://evil.example.com")
    assert r.status_code == 400
    assert "access-control-allow-origin" not in r.headers


def test_simple_request_from_other_origin_gets_no_cors_header(client):
    r = client.get("/api/posts/", headers={"Origin": "https://evil.example.com"})
    assert "access-control-allow-origin" not in r.headers


def test_credentials_are_not_allowed(client):
    r = client.get("/api/posts/", headers={"Origin": ALLOWED})
    assert r.headers["access-control-allow-origin"] == ALLOWED
    assert "access-control-allow-credentials" not in r.headers


def test_unused_methods_are_not_allowed(client):
    assert preflight(client, ALLOWED, method="PATCH").status_code == 400


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("https://a.com,https://b.com", ["https://a.com", "https://b.com"]),
        (" https://a.com/ , https://b.com ", ["https://a.com", "https://b.com"]),
        ('["https://a.com/", "https://b.com"]', ["https://a.com", "https://b.com"]),
    ],
)
def test_cors_origins_parsing(monkeypatch, raw, expected):
    monkeypatch.setenv("CORS_ORIGINS", raw)
    assert Settings().CORS_ORIGINS == expected
