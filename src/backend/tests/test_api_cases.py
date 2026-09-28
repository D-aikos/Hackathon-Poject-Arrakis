from fastapi.testclient import TestClient
from src.backend.app.main import app

client = TestClient(app)

def test_create_case():
    response = client.post("/api/cases/?name=Test")
    assert response.status_code == 201
    assert "case_id" in response.json()

def test_get_case_not_found():
    response = client.get("/api/cases/NONEXISTENT")
    assert response.status_code == 404
