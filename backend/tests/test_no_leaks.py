"""
Regression: no endpoint may return password hashes
"""


def test_no_endpoint_returns_password_hash(client, alice, bob, make_post):
    post = make_post(alice)
    client.post("/api/comments/", json={"content": "c", "post_id": post["id"]}, headers=bob["headers"])
    client.post("/api/friends/", json={"friend_id": bob["id"]}, headers=alice["headers"])

    responses = [
        client.get("/api/users/"),
        client.get(f"/api/users/{alice['id']}"),
        client.get("/api/users/me", headers=alice["headers"]),
        client.put(f"/api/users/{alice['id']}", json={"bio": "x"}, headers=alice["headers"]),
        client.get("/api/posts/"),
        client.get(f"/api/posts/{post['id']}"),
        client.get(f"/api/posts/user/{alice['id']}"),
        client.put(f"/api/posts/{post['id']}", json={"content": "y"}, headers=alice["headers"]),
        client.get(f"/api/comments/post/{post['id']}"),
        client.get(f"/api/friends/{alice['id']}"),
        client.get(f"/api/feed/{alice['id']}", headers=alice["headers"]),
        client.get("/api/feed/public"),
        client.get("/api/search/?q=a"),
        client.get("/api/search/users?q=a"),
        client.get("/api/search/posts?q=y"),
    ]
    for r in responses:
        assert r.status_code == 200, (r.url, r.text)
        assert "hashed_password" not in r.text, r.url
        assert "argon2" not in r.text, r.url


def test_public_endpoints_do_not_return_emails(client, alice, bob, make_post):
    post = make_post(alice)
    client.post("/api/comments/", json={"content": "c", "post_id": post["id"]}, headers=bob["headers"])
    client.post("/api/friends/", json={"friend_id": bob["id"]}, headers=alice["headers"])

    # Seen by bob (or anyone)
    # none of these may include alice's or bob's email
    responses = [
        client.get("/api/users/"),
        client.get(f"/api/users/{alice['id']}"),
        client.get("/api/posts/"),
        client.get(f"/api/posts/{post['id']}"),
        client.get(f"/api/posts/user/{alice['id']}"),
        client.get(f"/api/comments/post/{post['id']}"),
        client.get(f"/api/friends/{alice['id']}"),
        client.get(f"/api/feed/{alice['id']}", headers=alice["headers"]),
        client.get("/api/feed/public"),
        client.get("/api/search/?q=a"),
        client.get("/api/search/users?q=example"),
        client.get("/api/search/posts?q=hello"),
        client.post("/api/posts/", json={"content": "new"}, headers=alice["headers"]),
        client.post("/api/comments/", json={"content": "c2", "post_id": post["id"]}, headers=bob["headers"]),
    ]
    for r in responses:
        assert r.status_code in (200, 201), (r.url, r.text)
        assert "@example.com" not in r.text, r.url
        assert '"email"' not in r.text, r.url


def test_own_account_endpoints_include_email(client, alice):
    from tests.conftest import PASSWORD

    me = client.get("/api/users/me", headers=alice["headers"])
    assert me.json()["email"] == "alice@example.com"

    login = client.post("/api/users/login", json={"username": "alice", "password": PASSWORD})
    assert login.json()["user"]["email"] == "alice@example.com"

    updated = client.put(f"/api/users/{alice['id']}", json={"bio": "hi"}, headers=alice["headers"])
    assert updated.json()["email"] == "alice@example.com"


def test_signup_response_includes_own_email(client):
    from tests.conftest import PASSWORD

    r = client.post(
        "/api/users/",
        json={"username": "dave", "email": "dave@example.com", "full_name": "Dave", "password": PASSWORD},
    )
    assert r.json()["email"] == "dave@example.com"
