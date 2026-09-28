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
