"""
Friend connections and feeds
"""


def add_friend(client, user, friend_id):
    return client.post("/api/friends/", json={"friend_id": friend_id}, headers=user["headers"])


def remove_friend(client, user, friend_id):
    return client.request("DELETE", "/api/friends/", json={"friend_id": friend_id}, headers=user["headers"])


def friend_ids(client, user_id):
    return [u["id"] for u in client.get(f"/api/friends/{user_id}").json()]


def test_add_friend_is_bidirectional(client, alice, bob):
    assert add_friend(client, alice, bob["id"]).status_code == 201
    assert friend_ids(client, alice["id"]) == [bob["id"]]
    assert friend_ids(client, bob["id"]) == [alice["id"]]


def test_add_friend_requires_auth(client, bob):
    assert client.post("/api/friends/", json={"friend_id": bob["id"]}).status_code == 401


def test_cannot_friend_on_behalf_of_someone_else(client, alice, bob, make_user):
    carol = make_user("carol")
    # Spoofed user_id in the body is ignored: alice is the one befriending carol
    add_friend_body = {"user_id": bob["id"], "friend_id": carol["id"]}
    assert client.post("/api/friends/", json=add_friend_body, headers=alice["headers"]).status_code == 201
    assert friend_ids(client, bob["id"]) == []
    assert friend_ids(client, alice["id"]) == [carol["id"]]


def test_cannot_friend_self(client, alice):
    assert add_friend(client, alice, alice["id"]).status_code == 400


def test_cannot_add_friend_twice(client, alice, bob):
    add_friend(client, alice, bob["id"])
    assert add_friend(client, alice, bob["id"]).status_code == 400


def test_add_missing_user(client, alice):
    assert add_friend(client, alice, 999).status_code == 404


def test_remove_friend(client, alice, bob):
    add_friend(client, alice, bob["id"])
    assert remove_friend(client, bob, alice["id"]).status_code == 204
    assert friend_ids(client, alice["id"]) == []


def test_remove_non_friend(client, alice, bob):
    assert remove_friend(client, alice, bob["id"]).status_code == 400


def test_feed_has_own_and_friends_posts_only(client, alice, bob, make_user, make_post):
    carol = make_user("carol")
    make_post(alice, "from alice")
    make_post(bob, "from bob")
    make_post(carol, "from carol")
    add_friend(client, alice, bob["id"])

    r = client.get(f"/api/feed/{alice['id']}", headers=alice["headers"])
    assert r.status_code == 200
    assert {p["content"] for p in r.json()["posts"]} == {"from alice", "from bob"}


def test_cannot_read_other_users_feed(client, alice, bob):
    assert client.get(f"/api/feed/{bob['id']}", headers=alice["headers"]).status_code == 403


def test_feed_requires_auth(client, alice):
    assert client.get(f"/api/feed/{alice['id']}").status_code == 401


def test_public_feed(client, alice, make_post):
    make_post(alice, "public post")
    r = client.get("/api/feed/public")
    assert r.status_code == 200
    assert r.json()["count"] == 1
