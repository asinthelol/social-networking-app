"""
Image uploads
"""

from app import upload_utils

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16


def test_upload_requires_auth(client):
    for path in ("/api/upload/profile-picture", "/api/upload/post-image"):
        r = client.post(path, files={"file": ("a.png", PNG, "image/png")})
        assert r.status_code == 401


def test_upload_post_image(client, alice):
    r = client.post("/api/upload/post-image", files={"file": ("a.png", PNG, "image/png")}, headers=alice["headers"])
    assert r.status_code == 200
    body = r.json()
    assert body["file_url"] == f"/uploads/post_images/{body['filename']}"
    assert (upload_utils.POST_IMAGES_DIR / body["filename"]).read_bytes() == PNG


def test_upload_uses_random_filename(client, alice):
    r = client.post(
        "/api/upload/profile-picture",
        files={"file": ("../../evil.png", PNG, "image/png")},
        headers=alice["headers"],
    )
    assert r.status_code == 200
    name = r.json()["filename"]
    assert "/" not in name and ".." not in name and name.endswith(".png")


def test_upload_rejects_disallowed_extension(client, alice):
    r = client.post("/api/upload/post-image", files={"file": ("x.html", b"<script>", "text/html")}, headers=alice["headers"])
    assert r.status_code == 400


def test_upload_rejects_large_file(client, alice):
    big = b"\x00" * (upload_utils.MAX_FILE_SIZE + 1)
    r = client.post("/api/upload/post-image", files={"file": ("a.png", big, "image/png")}, headers=alice["headers"])
    assert r.status_code == 400
