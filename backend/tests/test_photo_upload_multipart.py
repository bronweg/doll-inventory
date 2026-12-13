import base64
import os
from pathlib import Path

# 1x1 transparent PNG
PNG_BYTES = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGNgYGD4DwABBAEAwS2OUAAAAABJRU5ErkJggg=="
)


def test_photo_upload_multipart(client, home_container_id):
    doll_id = client.post(
        "/api/dolls", json={"name": "Photo Doll", "container_id": home_container_id}
    ).json()["id"]

    response = client.post(
        f"/api/dolls/{doll_id}/photos",
        files={"file": ("doll.png", PNG_BYTES, "image/png")},
    )
    assert response.status_code == 201
    photo = response.json()
    assert photo["doll_id"] == doll_id
    assert photo["is_primary"] is True
    assert photo["url"].startswith("/media/")

    # stored on disk, byte for byte
    stored = Path(os.environ["PHOTOS_DIR"]) / photo["url"].removeprefix("/media/")
    assert stored.read_bytes() == PNG_BYTES

    # served back through the media route
    media = client.get(photo["url"])
    assert media.status_code == 200
    assert media.content == PNG_BYTES

    # listed for the doll and exposed as the doll's primary photo
    photos = client.get(f"/api/dolls/{doll_id}/photos").json()
    assert photos["primary_photo_id"] == photo["id"]
    assert client.get(f"/api/dolls/{doll_id}").json()["primary_photo_url"] == photo["url"]


def test_photo_upload_rejects_non_image(client, home_container_id):
    doll_id = client.post(
        "/api/dolls", json={"name": "No Photo Doll", "container_id": home_container_id}
    ).json()["id"]
    response = client.post(
        f"/api/dolls/{doll_id}/photos",
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )
    assert response.status_code == 400
