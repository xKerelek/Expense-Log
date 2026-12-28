from fastapi.testclient import TestClient
from app.main import create_app

def test_user_can_register_and_login(tmp_path):
    app = create_app(db_path=str(tmp_path / "test.db"))
    client = TestClient(app)

    register_res = client.post(
        "/api/auth/register",
        json={"username": "karol", "password": "tymczasowe123"},
    )
    assert register_res.status_code == 201
    assert register_res.json()["username"] == "karol"
    assert "password" not in register_res.json()

    login_res = client.post(
        "/api/auth/login",
        json={"username": "karol", "password": "tymczasowe123"},
    )
    assert login_res.status_code == 200
    body=login_res.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"

def test_login_rejects_wrong_password(tmp_path):
    app = create_app(db_path=str(tmp_path / "test.db"))
    client = TestClient(app)

    client.post(
        "/api/auth/register",
        json={"username": "karol", "password": "tymczasowe123"}
    )
    login_res = client.post(
        "/api/auth/login",
        json={"username": "karol", "password": "123tymczasowe"}
    )
    assert login_res.status_code == 401

def test_register_rejects_duplicate_username(tmp_path):
    app = create_app(db_path=str(tmp_path / "test.db"))
    client = TestClient(app)

    client.post(
        "/api/auth/register",
        json={"username": "karol", "password": "tymczasowe123"}
    )
    second_res = client.post(
        "/api/auth/register",
        json={"username": "karol", "password": "tymczasowe123456"}
    )
    assert second_res.status_code == 409