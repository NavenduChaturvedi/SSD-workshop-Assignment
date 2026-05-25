from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


def test_create_list_complete_delete():
    # create
    resp = client.post("/todos", json={"title": "Buy milk", "priority": "high"})
    assert resp.status_code == 201
    data = resp.json()
    todo_id = data["id"]
    assert data["title"] == "Buy milk"
    assert data["priority"] == "high"
    assert data["status"] == "open"

    # list
    resp = client.get("/todos")
    assert resp.status_code == 200
    items = resp.json()
    assert any(t["id"] == todo_id for t in items)

    # complete
    resp = client.patch(f"/todos/{todo_id}/complete")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "complete"

    # delete
    resp = client.delete(f"/todos/{todo_id}")
    assert resp.status_code == 204


def test_update_and_pagination():
    # create multiple todos
    ids = []
    for i in range(1, 16):
        resp = client.post("/todos", json={"title": f"Task {i}", "priority": "low"})
        assert resp.status_code == 201
        ids.append(resp.json()["id"]) if isinstance(resp.json(), list) else ids.append(resp.json()["id"])

    # update one todo
    tid = ids[0]
    resp = client.patch(f"/todos/{tid}", json={"title": "Updated title", "priority": "high"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["title"] == "Updated title"
    assert data["priority"] == "high"

    # pagination: per_page=5 should return 5 items
    resp = client.get("/todos?page=1&per_page=5")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) == 5
