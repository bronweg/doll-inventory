def test_doll_crud(client, home_container_id):
    # create
    created = client.post("/api/dolls", json={"name": "Alice", "container_id": home_container_id})
    assert created.status_code == 201
    doll = created.json()
    assert doll["name"] == "Alice"
    assert doll["container_id"] == home_container_id
    doll_id = doll["id"]

    # read
    fetched = client.get(f"/api/dolls/{doll_id}")
    assert fetched.status_code == 200
    assert fetched.json()["name"] == "Alice"
    listed = client.get("/api/dolls").json()
    assert doll_id in [d["id"] for d in listed["items"]]

    # update
    updated = client.patch(f"/api/dolls/{doll_id}", json={"name": "Alice Renamed"})
    assert updated.status_code == 200
    assert updated.json()["name"] == "Alice Renamed"
    assert client.get(f"/api/dolls/{doll_id}").json()["name"] == "Alice Renamed"

    # delete (soft delete: hidden from reads and lists)
    deleted = client.delete(f"/api/dolls/{doll_id}")
    assert deleted.status_code == 204
    assert client.get(f"/api/dolls/{doll_id}").status_code == 404
    listed = client.get("/api/dolls").json()
    assert doll_id not in [d["id"] for d in listed["items"]]


def test_create_doll_rejects_empty_name(client, home_container_id):
    response = client.post("/api/dolls", json={"name": "", "container_id": home_container_id})
    assert response.status_code == 422
