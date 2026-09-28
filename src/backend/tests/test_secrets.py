from fastapi.testclient import TestClient
from src.backend.app.main import app

client = TestClient(app)

def test_no_secret_fields_in_routes():
    response = client.get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    schemas = schema.get("components", {}).get("schemas", {})
    
    # Assert no secret like 'api_key', 'password', 'secret' in the properties
    for name, s in schemas.items():
        properties = s.get("properties", {})
        for prop in properties.keys():
            lower_prop = prop.lower()
            assert "api_key" not in lower_prop, f"Secret field '{prop}' exposed in schema '{name}'!"
            assert "password" not in lower_prop, f"Secret field '{prop}' exposed in schema '{name}'!"
