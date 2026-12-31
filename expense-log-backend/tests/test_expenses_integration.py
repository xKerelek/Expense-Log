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

def test_user_can_delete_own_expenses(tmp_path):
    client = TestClient(create_app(db_path=str(tmp_path / "test.db")))
    headers = auth_headers(client, username="karol", password="tymczasowe123")

    created = client.post(
        "/api/expenses",
        json={"description": "Bilet", "amount": 6.74, "category": "Transport"},
        headers=headers,
    ).json()

    delete_res = client.delete(f"/api/expenses/{created['id']}", headers=headers)
    assert delete_res.status_code == 204

    list_res = client.get("/api/expenses", headers=headers)
    assert list_res.json()["expenses"] == []

def test_user_cannot_delete_or_see_another_user_expense_idor(tmp_path):
    client = TestClient(create_app(db_path=str(tmp_path / "test.db")))
    karol_headers = auth_headers(client, username="karol", password="tymczasowe123")
    anna_headers = auth_headers(client, username="anna", password="dwaBulkiKielbasa2")

    created = client.post(
        "/api/expenses",
        json={"description": "Wydatek", "amount": 500.0, "category": "Inne"},
        headers=karol_headers,
    ).json()

    anna_list = client.get("/api/expenses", headers=anna_headers)
    assert anna_list.json()["expenses"] == []

    idor_delete = client.delete(
        f"/api/expenses/{created['id']}",
        headers=anna_headers,
    )
    assert idor_delete.status_code == 404

    karol_list = client.get("/api/expenses", headers=karol_headers)
    assert len(karol_list.json()["expenses"]) == 1

def test_user_can_update_own_expenses(tmp_path):
    client = TestClient(create_app(db_path=str(tmp_path / "test.db")))
    headers = auth_headers(client, username="karol", password="tymczasowe123")

    created = client.post(
        "/api/expenses",
        json={"description": "Kawa", "amount": 15.0, "category": "Jedzenie"},
        headers=headers,
    ).json()

    update_res = client.put(
        f"/api/expenses/{created['id']}",
        json={"description": "Obiad", "amount": 35.0, "category": "Jedzenie"},
        headers=headers,
    )
    assert update_res.status_code == 200
    assert update_res.json()["description"] == "Obiad"
    assert update_res.json()["amount"] == 35.0

def test_user_cannot_update_another_user_expense_idor(tmp_path):
    client = TestClient(create_app(db_path=str(tmp_path / "test.db")))
    karol_headers = auth_headers(client, username="karol", password="tymczasowe123")
    anna_headers = auth_headers(client, username="anna", password="dwaBulkiKielbasa2")

    created = client.post(
        "/api/expenses",
        json={"description": "Kawa", "amount": 15.0, "category": "Jedzenie"},
        headers=karol_headers,
    ).json()

    idor_res = client.put(
        f"/api/expenses/{created['id']}",
        json={"description": "Zhakowane", "amount": 1.0, "category": "Inne"},
        headers=anna_headers,
    )
    assert idor_res.status_code == 404

def test_list_expenses_can_filter_by_category(tmp_path):
    client = TestClient(create_app(db_path=str(tmp_path / "test.db")))
    headers = auth_headers(client, "karol", "tymczasowe123")

    client.post(
        "/api/expenses",
        json={"description": "Kawa", "amount": 15.0, "category": "Jedzenie"},
        headers=headers,
    )
    client.post(
        "/api/expenses",
        json={"description": "Bilet", "amount": 10.0, "category": "Transport"},
        headers=headers,
    )

    res = client.get("/api/expenses", params={"category": "Jedzenie"}, headers=headers)
    assert res.status_code == 200
    body = res.json()
    assert len(body["expenses"]) == 1
    assert body["expenses"][0]["category"] == "Jedzenie"
    assert body["summary"]["total"] == 15.0


def test_category_filter_is_safe_against_sql_injection(tmp_path):
    client = TestClient(create_app(db_path=str(tmp_path / "test.db")))
    headers = auth_headers(client, "karol", "tymczasowe123")

    client.post(
        "/api/expenses",
        json={"description": "Kawa", "amount": 15.0, "category": "Jedzenie"},
        headers=headers,
    )

    res = client.get(
        "/api/expenses",
        params={"category": "' OR '1'='1"},
        headers=headers,
    )
    assert res.status_code == 200
    assert res.json()["expenses"] == []

def test_export_csv_returns_only_own_expenses_and_neutralizes_formulas(tmp_path):
    client = TestClient(create_app(db_path=str(tmp_path / "test.db")))
    karol_headers = auth_headers(client, "karol", "tymczasowe123")
    anna_headers = auth_headers(client, "anna", "dwaBulkiKielbasa2")

    client.post(
        "/api/expenses",
        json={
            "description": '=HYPERLINK("http://evil.com","Kliknij")',
            "amount": 25.0,
            "category": "Jedzenie",
        },
        headers=karol_headers,
    )
    client.post(
        "/api/expenses",
        json={"description": "Sekret Anny", "amount": 999.0, "category": "Inne"},
        headers=anna_headers,
    )

    res = client.get("/api/expenses/export", headers=karol_headers)
    assert res.status_code == 200
    assert res.headers["content-type"].startswith("text/csv")
    assert "attachment" in res.headers["content-disposition"]
    assert "'=HYPERLINK" in res.text
    assert "Sekret Anny" not in res.text