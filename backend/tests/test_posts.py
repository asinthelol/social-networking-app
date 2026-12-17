"""
Post create, update, and delete permissions
"""


def test_create_post_requires_auth(client):
    assert client.post("/api/posts/", json={"content": "x"}).status_code == 401


def test_create_post_author_comes_from_token(client, alice, bob):
    # A spoofed user_id in the body must be ignored
    r = client.post("/api/posts/", json={"content": "hi", "user_id": bob["id"]}, headers=alice["headers"])
    assert r.status_code == 201
    assert r.json()["user_id"] == alice["id"]
    assert r.json()["author"]["username"] == "alice"


def test_update_own_post(client, alice, make_post):
    post = make_post(alice)
    r = client.put(f"/api/posts/{post['id']}", json={"content": "edited"}, headers=alice["headers"])
    assert r.status_code == 200
    assert r.json()["content"] == "edited"


def test_cannot_update_other_users_post(client, alice, bob, make_post):
    post = make_post(alice)
    r = client.put(f"/api/posts/{post['id']}", json={"content": "pwned"}, headers=bob["headers"])
    assert r.status_code == 403
    assert client.get(f"/api/posts/{post['id']}").json()["content"] == "hello world"


def test_update_post_requires_auth(client, alice, make_post):
    post = make_post(alice)
    assert client.put(f"/api/posts/{post['id']}", json={"content": "x"}).status_code == 401


def test_delete_own_post(client, alice, make_post):
    post = make_post(alice)
    assert client.delete(f"/api/posts/{post['id']}", headers=alice["headers"]).status_code == 204
    assert client.get(f"/api/posts/{post['id']}").status_code == 404


def test_cannot_delete_other_users_post(client, alice, bob, make_post):
    post = make_post(alice)
    # The old ?user_id= parameter must not be trusted
    r = client.delete(f"/api/posts/{post['id']}?user_id={alice['id']}", headers=bob["headers"])
    assert r.status_code == 403
    assert client.get(f"/api/posts/{post['id']}").status_code == 200


def test_admin_can_delete_any_post(client, alice, admin, make_post):
    post = make_post(alice)
    assert client.delete(f"/api/posts/{post['id']}", headers=admin["headers"]).status_code == 204


def test_missing_post_returns_404(client, alice):
    assert client.get("/api/posts/999").status_code == 404
    assert client.delete("/api/posts/999", headers=alice["headers"]).status_code == 404
