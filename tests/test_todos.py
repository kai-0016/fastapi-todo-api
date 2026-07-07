import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app.database import get_session
from app.main import app


@pytest.fixture()
def client() -> TestClient:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)

    def get_test_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = get_test_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def auth_headers(
    client: TestClient,
    username: str = "kai",
    password: str = "strong-password",
) -> dict[str, str]:
    register_response = client.post(
        "/auth/register",
        json={"username": username, "password": password},
    )
    assert register_response.status_code == 201

    token_response = client.post(
        "/auth/token",
        data={"username": username, "password": password},
    )
    assert token_response.status_code == 200

    token = token_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_register_login_and_read_current_user(client: TestClient) -> None:
    headers = auth_headers(client)

    response = client.get("/auth/me", headers=headers)

    assert response.status_code == 200
    assert response.json()["username"] == "kai"


def test_create_and_read_todo(client: TestClient) -> None:
    headers = auth_headers(client)
    create_response = client.post(
        "/todos",
        json={"title": "Write tests"},
        headers=headers,
    )

    assert create_response.status_code == 201
    created = create_response.json()
    assert created["id"] == 1
    assert created["title"] == "Write tests"
    assert created["completed"] is False

    read_response = client.get("/todos/1", headers=headers)

    assert read_response.status_code == 200
    assert read_response.json()["title"] == "Write tests"


def test_list_todos_supports_completed_filter(client: TestClient) -> None:
    headers = auth_headers(client)
    client.post("/todos", json={"title": "Done", "completed": True}, headers=headers)
    client.post("/todos", json={"title": "Open", "completed": False}, headers=headers)

    response = client.get("/todos", params={"completed": True}, headers=headers)

    assert response.status_code == 200
    todos = response.json()
    assert len(todos) == 1
    assert todos[0]["title"] == "Done"


def test_update_todo(client: TestClient) -> None:
    headers = auth_headers(client)
    client.post("/todos", json={"title": "Old title"}, headers=headers)

    response = client.patch(
        "/todos/1",
        json={"title": "New title", "completed": True},
        headers=headers,
    )

    assert response.status_code == 200
    updated = response.json()
    assert updated["title"] == "New title"
    assert updated["completed"] is True


def test_delete_todo(client: TestClient) -> None:
    headers = auth_headers(client)
    client.post("/todos", json={"title": "Delete me"}, headers=headers)

    delete_response = client.delete("/todos/1", headers=headers)
    read_response = client.get("/todos/1", headers=headers)

    assert delete_response.status_code == 204
    assert read_response.status_code == 404


def test_create_todo_validates_title(client: TestClient) -> None:
    headers = auth_headers(client)
    response = client.post("/todos", json={"title": ""}, headers=headers)

    assert response.status_code == 422


def test_todo_requires_login(client: TestClient) -> None:
    response = client.get("/todos")

    assert response.status_code == 401


def test_users_cannot_read_each_others_todos(client: TestClient) -> None:
    kai_headers = auth_headers(client, username="kai", password="strong-password")
    lin_headers = auth_headers(client, username="lin", password="another-password")
    client.post("/todos", json={"title": "Private todo"}, headers=kai_headers)

    response = client.get("/todos/1", headers=lin_headers)

    assert response.status_code == 404
