import os
import subprocess

def create_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content.strip() + "\n")

# test_secrets.py
create_file("src/backend/tests/test_secrets.py", """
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
""")

# test_concurrency.py
create_file("src/backend/tests/test_concurrency.py", """
import asyncio
from fastapi.testclient import TestClient
from src.backend.app.main import app
from src.backend.app.models.case import CaseStatus

client = TestClient(app)

def test_concurrent_investigations():
    case1 = client.post("/api/cases/?name=C1").json()
    case2 = client.post("/api/cases/?name=C2").json()
    
    c1_id = case1["case_id"]
    c2_id = case2["case_id"]
    
    # Start both
    r1 = client.post(f"/api/cases/{c1_id}/investigate?force=true")
    r2 = client.post(f"/api/cases/{c2_id}/investigate?force=true")
    
    assert r1.status_code == 200
    assert r2.status_code == 200
    
    import time
    time.sleep(2)  # wait for mock processing
    
    st1 = client.get(f"/api/cases/{c1_id}/status").json()
    st2 = client.get(f"/api/cases/{c2_id}/status").json()
    
    assert st1["status"] in ["PROCESSING", "COMPLETED"]
    assert st2["status"] in ["PROCESSING", "COMPLETED"]
""")

# Also need tests for storage, schemas, services to bump coverage
create_file("src/backend/tests/test_storage.py", """
from src.backend.app.storage.memory import InMemoryCaseRepository
from src.backend.app.models.case import CaseModel
from src.backend.app.schemas.common import CaseStatus
import datetime
import uuid

def test_memory_repo():
    repo = InMemoryCaseRepository()
    c = CaseModel(
        case_id="123",
        name="test",
        status=CaseStatus.CREATED,
        created_at=datetime.datetime.utcnow()
    )
    repo.create_case(c)
    assert len(repo.list_cases()) == 1
    assert repo.get_case("123").name == "test"
    repo.set_status("123", CaseStatus.PROCESSING)
    assert repo.get_case("123").status == CaseStatus.PROCESSING
""")

# Ensure pytest-cov is installed
os.system("pip install pytest-cov")

# Update openapi export to be fully correct
os.system("python src/scripts/export_openapi.py")

print("Tests added.")
