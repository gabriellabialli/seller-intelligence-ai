from fastapi.testclient import TestClient
from backend.main import app


client = TestClient(app)


def test_root_status():
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.json() == {
        "status": "running",
        "project": "Seller Intelligence AI",
        "version": "1.0.0",
    }
