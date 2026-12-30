from fastapi.testclient import TestClient
from app.main import create_app

def auth_headers(client: TestClient, username: str, password: str) -> dict[str, str]:
    client.post("/api/auth/register", json={"username": username, "password": password})
    res = client.post("/api/auth/login", json={"username": username, "password": password})
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_authenticated_user_can_create_and_list_expenses(tmp_path):
    client = TestClient(create_app(db_path=str(tmp_path / "test.db")))
    headers = auth_headers(client, username="karol", password="tymczasowe123")

    create_res = client.post(
        "/api/expenses",
        json={"description": "Kawa", "amount": 15.5, "category": "Jedzenie"},
        headers=headers,
    )
    assert create_res.status_code == 201
    assert create_res.json()["description"] == "Kawa"

    list_res = client.get("/api/expenses", headers=headers)
    assert list_res.status_code == 200
    body = list_res.json()
    assert len(body["expenses"]) == 1
    assert body["summary"]["total"] == 15.5

def test_create_expense_rejects_mass_assignment_fields(tmp_path):
    client = TestClient(create_app(db_path=str(tmp_path / "test.db")))
    headers = auth_headers(client, username="karol", password="tymczasowe123")

    res = client.post(
        "/api/expenses",
        json={
            "description": "Kawa",
            "amount": 15.5,
            "category": "Jedzenie",
            "user_id": 999,
            "role": "admin",
        },
        headers=headers,
    )
    assert res.status_code == 422
