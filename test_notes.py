import pytest

from app import app, notes


@pytest.fixture()
def client():
    app.config.update(TESTING=True)
    notes.clear()
    with app.test_client() as c:
        yield c
    notes.clear()


def _create(client, title="Hello", content="World"):
    resp = client.post("/notes", json={"title": title, "content": content})
    assert resp.status_code == 201
    return resp.get_json()


def test_create_note_fields(client):
    note = _create(client)
    assert note["id"]
    assert note["title"] == "Hello"
    assert note["content"] == "World"
    assert note["created_at"] == note["updated_at"]


def test_create_invalid_title(client):
    resp = client.post("/notes", json={"content": "x"})
    assert resp.status_code == 400


def test_create_missing_content(client):
    resp = client.post("/notes", json={"title": "t"})
    assert resp.status_code == 400


def test_create_invalid_json(client):
    resp = client.post("/notes", data="not-json", content_type="application/json")
    assert resp.status_code == 400


def test_list_notes(client):
    _create(client, "a", "1")
    _create(client, "b", "2")
    resp = client.get("/notes")
    assert resp.status_code == 200
    body = resp.get_json()
    assert isinstance(body, list)
    assert len(body) == 2


def test_get_note(client):
    note = _create(client)
    resp = client.get(f"/notes/{note['id']}")
    assert resp.status_code == 200
    assert resp.get_json()["id"] == note["id"]


def test_get_note_not_found(client):
    resp = client.get("/notes/does-not-exist")
    assert resp.status_code == 404


def test_update_note(client):
    note = _create(client, "old", "old-content")
    resp = client.put(f"/notes/{note['id']}", json={"title": "new", "content": "new-content"})
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["title"] == "new"
    assert body["content"] == "new-content"
    assert body["updated_at"] != note["updated_at"]


def test_update_partial(client):
    note = _create(client, "keep")
    resp = client.put(f"/notes/{note['id']}", json={"content": "added"})
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["title"] == "keep"
    assert body["content"] == "added"


def test_update_not_found(client):
    resp = client.put("/notes/nope", json={"title": "x"})
    assert resp.status_code == 404


def test_update_no_fields(client):
    note = _create(client)
    resp = client.put(f"/notes/{note['id']}", json={})
    assert resp.status_code == 400


def test_delete_note(client):
    note = _create(client)
    resp = client.delete(f"/notes/{note['id']}")
    assert resp.status_code == 204
    assert resp.data == b""
    assert client.get(f"/notes/{note['id']}").status_code == 404


def test_delete_not_found(client):
    resp = client.delete("/notes/nope")
    assert resp.status_code == 404


def test_unknown_route(client):
    resp = client.get("/unknown")
    assert resp.status_code == 404