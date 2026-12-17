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
