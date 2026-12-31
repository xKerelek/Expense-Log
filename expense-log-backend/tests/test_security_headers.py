from fastapi.testclient import TestClient

from app.main import create_app


def test_responses_include_security_headers(tmp_path):
    client = TestClient(create_app(db_path=str(tmp_path / "test.db")))

    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.headers["x-content-type-options"] == "nosniff"
    assert res.headers["x-frame-options"] == "DENY"
    assert "default-src 'self'" in res.headers["content-security-policy"]


def test_cors_allows_frontend_origin_and_blocks_unknown(tmp_path):
    client = TestClient(create_app(db_path=str(tmp_path / "test.db")))

    allowed = client.get("/api/health", headers={"Origin": "http://localhost:5173"})
    assert allowed.headers.get("access-control-allow-origin") == "http://localhost:5173"

    blocked = client.get("/api/health", headers={"Origin": "https://evil.example"})
    assert "access-control-allow-origin" not in blocked.headers