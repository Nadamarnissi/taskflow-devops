import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db
from app.schemas import TaskCreate


@pytest.fixture
def client(tmp_path):
    # Base de données isolée pour chaque test.
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False}
    )

    TestSession = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        with TestSession() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)
        engine.dispose()


def test_root(client):
    response = client.get("/")
    assert response.status_code == 200


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_task_lifecycle(client):
    # Création
    response = client.post("/tasks/", json={
        "title": "Test Task",
        "priority": "high"
    })

    assert response.status_code == 201
    task_id = response.json()["id"]

    # Lecture
    response = client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Test Task"

    # Liste
    response = client.get("/tasks/")
    assert response.status_code == 200
    assert len(response.json()) == 1

    # Modification
    response = client.put(f"/tasks/{task_id}", json={
        "title": "Updated Task",
        "status": "completed"
    })

    assert response.status_code == 200
    assert response.json()["status"] == "completed"

    # Suppression
    response = client.delete(f"/tasks/{task_id}")
    assert response.status_code == 204

    assert client.get(f"/tasks/{task_id}").status_code == 404


@pytest.mark.parametrize("method", ["GET", "PUT", "DELETE"])
def test_task_not_found(client, method):
    kwargs = {}

    if method == "PUT":
        kwargs["json"] = {"title": "Unknown Task"}

    response = client.request(method, "/tasks/999", **kwargs)
    assert response.status_code == 404


@pytest.mark.parametrize("payload", [
    {"title": ""},
    {"title": "Test", "priority": "invalid"},
    {"title": "Test", "status": "invalid"}
])
def test_invalid_task(client, payload):
    response = client.post("/tasks/", json=payload)
    assert response.status_code == 422


def test_task_default_values():
    task = TaskCreate(title="Test")

    assert task.status == "pending"
    assert task.priority == "medium"
    assert task.description is None