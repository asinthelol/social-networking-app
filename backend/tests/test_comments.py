"""
Comment create and delete permissions
"""

import pytest


@pytest.fixture
def post(alice, make_post):
    return make_post(alice)


def comment(client, author, post_id, content="nice"):
    return client.post(
        "/api/comments/", json={"content": content, "post_id": post_id}, headers=author["headers"]
    )


def test_create_comment_requires_auth(client, post):
    assert client.post("/api/comments/", json={"content": "x", "post_id": post["id"]}).status_code == 401


def test_create_comment_author_comes_from_token(client, alice, bob, post):
    r = client.post(
        "/api/comments/",
        json={"content": "hi", "post_id": post["id"], "user_id": alice["id"]},
        headers=bob["headers"],
    )
    assert r.status_code == 201
    assert r.json()["user_id"] == bob["id"]


def test_comment_on_missing_post(client, bob):
    assert comment(client, bob, 999).status_code == 404


def test_comment_author_can_delete(client, bob, post):
    c = comment(client, bob, post["id"]).json()
    assert client.delete(f"/api/comments/{c['id']}", headers=bob["headers"]).status_code == 204


def test_post_author_can_delete_comment_on_their_post(client, alice, bob, post):
    c = comment(client, bob, post["id"]).json()
    assert client.delete(f"/api/comments/{c['id']}", headers=alice["headers"]).status_code == 204


def test_other_user_cannot_delete_comment(client, bob, make_user, post):
    mallory = make_user("mallory")
    c = comment(client, bob, post["id"]).json()
    assert client.delete(f"/api/comments/{c['id']}", headers=mallory["headers"]).status_code == 403
    assert client.get(f"/api/comments/{c['id']}").status_code == 200


def test_admin_can_delete_any_comment(client, bob, admin, post):
    c = comment(client, bob, post["id"]).json()
    assert client.delete(f"/api/comments/{c['id']}", headers=admin["headers"]).status_code == 204


def test_delete_comment_requires_auth(client, bob, post):
    c = comment(client, bob, post["id"]).json()
    assert client.delete(f"/api/comments/{c['id']}").status_code == 401


def test_list_post_comments(client, bob, post):
    comment(client, bob, post["id"], "first")
    comment(client, bob, post["id"], "second")
    r = client.get(f"/api/comments/post/{post['id']}")
    assert r.status_code == 200
    assert [c["content"] for c in r.json()] == ["first", "second"]
