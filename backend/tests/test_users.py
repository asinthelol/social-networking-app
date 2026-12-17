"""
User profile update and delete permissions
"""


def test_update_own_profile(client, alice):
    r = client.put(f"/api/users/{alice['id']}", json={"bio": "hi"}, headers=alice["headers"])
    assert r.status_code == 200
    assert r.json()["bio"] == "hi"


def test_cannot_update_other_user(client, alice, bob):
    r = client.put(f"/api/users/{bob['id']}", json={"bio": "pwned"}, headers=alice["headers"])
    assert r.status_code == 403
    assert client.get(f"/api/users/{bob['id']}").json()["bio"] is None


def test_update_requires_auth(client, alice):
    assert client.put(f"/api/users/{alice['id']}", json={"bio": "x"}).status_code == 401


def test_update_username_must_be_unique(client, alice, bob):
    r = client.put(f"/api/users/{alice['id']}", json={"username": "bob"}, headers=alice["headers"])
    assert r.status_code == 400


def test_update_cannot_grant_admin(client, alice):
    client.put(f"/api/users/{alice['id']}", json={"is_admin": True}, headers=alice["headers"])
    assert client.get(f"/api/users/{alice['id']}").json()["is_admin"] is False


def test_cannot_delete_other_user(client, alice, bob):
    # The old ?current_user_id= parameter must not be trusted
    r = client.delete(f"/api/users/{bob['id']}?current_user_id={bob['id']}", headers=alice["headers"])
    assert r.status_code == 403
    assert client.get(f"/api/users/{bob['id']}").status_code == 200


def test_delete_own_account(client, alice):
    assert client.delete(f"/api/users/{alice['id']}", headers=alice["headers"]).status_code == 204
    assert client.get(f"/api/users/{alice['id']}").status_code == 404


def test_admin_can_delete_any_user(client, admin, bob):
    assert client.delete(f"/api/users/{bob['id']}", headers=admin["headers"]).status_code == 204


def test_delete_requires_auth(client, alice):
    assert client.delete(f"/api/users/{alice['id']}").status_code == 401
