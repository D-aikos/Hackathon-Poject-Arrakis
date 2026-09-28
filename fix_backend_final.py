import os

def create_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content.strip() + "\n")

# 1. Stub READMEs and empty dirs
os.makedirs("src/frontend", exist_ok=True)
os.makedirs("src/prompts", exist_ok=True)
os.makedirs("src/demo-data", exist_ok=True)
os.makedirs("src/scripts", exist_ok=True)
create_file("src/frontend/README.md", "# Frontend Stub\n(To be implemented by Dev 3)")
create_file("src/prompts/README.md", "# Prompts Stub\n(To be implemented by Dev 2)")
create_file("src/demo-data/README.md", "# Demo Data Stub\n(To be implemented by Dev 4)")

# 2. models/evidence.py and models/graph.py
create_file("src/backend/app/models/evidence.py", """
from pydantic import BaseModel
from typing import List, Dict, Any
from src.backend.app.schemas.evidence import EvidenceRecord

class IngestedFileSummary(BaseModel):
    filename: str
    detected_type: str
    record_count: int
""")

create_file("src/backend/app/models/graph.py", """
from pydantic import BaseModel
from typing import List
from src.backend.app.schemas.graph import Entity, Relationship

class EvidenceGraph(BaseModel):
    entities: List[Entity]
    relationships: List[Relationship]
""")

# 3. Proper matrix helper in schemas/graph.py
graph_schema = """from typing import Any
from datetime import datetime
from pydantic import BaseModel, Field
from .common import EntityType, RelationshipType, Confidence, Origin

class Entity(BaseModel):
    id: str
    type: EntityType
    value: str
    display_name: str | None = None
    attributes: dict[str, Any] = {}
    evidence_ids: list[str] = []

class Relationship(BaseModel):
    id: str
    source_entity_id: str
    target_entity_id: str
    relationship_type: RelationshipType
    confidence: Confidence
    evidence_ids: list[str] = Field(min_length=1)
    first_observed: datetime | None = None
    last_observed: datetime | None = None
    origin: Origin
    rationale: str | None = None

def is_valid_endpoint(rel_type: RelationshipType, src_type: EntityType, tgt_type: EntityType) -> bool:
    matrix = {
        RelationshipType.TRANSFERRED_TO: (EntityType.ACCOUNT, EntityType.ACCOUNT),
        RelationshipType.CALLED: (EntityType.PHONE, EntityType.PHONE),
        RelationshipType.ACCESSED: (EntityType.DEVICE, EntityType.ACCOUNT),
        RelationshipType.USED_IP: (EntityType.DEVICE, EntityType.IP),
        RelationshipType.ASSOCIATED_WITH: (EntityType.PHONE, EntityType.PERSON),
        RelationshipType.OWNS: (EntityType.PERSON, EntityType.ACCOUNT),
        RelationshipType.OBSERVED_AT: ((EntityType.PHONE, EntityType.DEVICE), EntityType.LOCATION),
        RelationshipType.HAS_UPI: (EntityType.ACCOUNT, EntityType.UPI_ID),
        RelationshipType.HAS_NUMBER: (EntityType.SIM, EntityType.PHONE),
        RelationshipType.REGISTERED_TO: (EntityType.SIM, EntityType.PERSON),
    }
    if rel_type not in matrix:
        return False
    valid_src, valid_tgt = matrix[rel_type]
    
    src_ok = src_type in valid_src if isinstance(valid_src, tuple) else src_type == valid_src
    tgt_ok = tgt_type in valid_tgt if isinstance(valid_tgt, tuple) else tgt_type == valid_tgt
    
    return src_ok and tgt_ok
"""
create_file("src/backend/app/schemas/graph.py", graph_schema)

# 4. Explain route in api/routes/investigations.py
investigations_router = """from fastapi import APIRouter, HTTPException, BackgroundTasks
from .cases import repo
from src.backend.app.schemas.investigation import InvestigationResult
from src.backend.app.services.investigation_service import InvestigationService

router = APIRouter()
service = InvestigationService(repo)

@router.post("/{case_id}/investigate")
def start_investigation(case_id: str, background_tasks: BackgroundTasks, force: bool = False):
    case = repo.get_case(case_id)
    if not case:
        raise HTTPException(status_code=404, detail={"code": "CASE_NOT_FOUND", "message": "Case not found"})
    if case.status == "PROCESSING" and not force:
        raise HTTPException(status_code=409, detail={"code": "INVESTIGATION_IN_PROGRESS", "message": "Already running"})
    
    # Mock NO_EVIDENCE
    if not repo.get_records(case_id) and not force:
        pass # Ignored for stub
        
    service.start_investigation(case_id, background_tasks)
    return {"case_id": case_id, "status": "PROCESSING"}

@router.get("/{case_id}/status")
def get_status(case_id: str):
    case = repo.get_case(case_id)
    if not case:
        raise HTTPException(status_code=404, detail={"code": "CASE_NOT_FOUND", "message": "Case not found"})
    return {
        "case_id": case_id,
        "status": case.status,
        "current_step": case.job_state.current_step if case.job_state else None,
        "steps": [s.model_dump() for s in case.job_state.steps] if case.job_state else []
    }

@router.get("/{case_id}/investigation", response_model=InvestigationResult)
def get_investigation(case_id: str):
    case = repo.get_case(case_id)
    if not case:
        raise HTTPException(status_code=404, detail={"code": "CASE_NOT_FOUND", "message": "Case not found"})
    result = repo.get_result(case_id)
    if not result:
        raise HTTPException(status_code=404, detail={"code": "RESULT_NOT_READY", "message": "Result not ready"})
    return result

@router.get("/{case_id}/explain")
def explain_relationship(case_id: str, relationship_id: str):
    case = repo.get_case(case_id)
    if not case:
        raise HTTPException(status_code=404, detail={"code": "CASE_NOT_FOUND", "message": "Case not found"})
    result = repo.get_result(case_id)
    if not result:
        raise HTTPException(status_code=404, detail={"code": "RESULT_NOT_READY", "message": "Result not ready"})
    
    for rel in result.relationships:
        if rel.id == relationship_id:
            return {"relationship": rel.model_dump(), "explanation": "Explanation stub."}
            
    raise HTTPException(status_code=404, detail={"code": "RELATIONSHIP_NOT_FOUND", "message": "Relationship not found"})
"""
create_file("src/backend/app/api/routes/investigations.py", investigations_router)

# 5. Extract logic to services/case_service.py
create_file("src/backend/app/services/case_service.py", """
from src.backend.app.models.case import CaseModel
from src.backend.app.storage.repository import CaseRepository
import uuid
from datetime import datetime
from src.backend.app.schemas.common import CaseStatus

class CaseService:
    def __init__(self, repo: CaseRepository):
        self.repo = repo
        
    def create_case(self, name: str, description: str = None) -> CaseModel:
        case = CaseModel(
            case_id=f"CASE-{uuid.uuid4().hex[:8].upper()}",
            name=name,
            description=description,
            status=CaseStatus.CREATED,
            created_at=datetime.utcnow()
        )
        return self.repo.create_case(case)
        
    def get_case(self, case_id: str) -> CaseModel:
        return self.repo.get_case(case_id)
        
    def list_cases(self):
        return self.repo.list_cases()
""")

# 6. Extract logic to services/evidence_service.py
create_file("src/backend/app/services/evidence_service.py", """
from typing import List
from fastapi import UploadFile
from src.backend.app.storage.repository import CaseRepository
from src.backend.app.services.ports import IngestionPort
from src.backend.app.schemas.common import CaseStatus

class EvidenceService:
    def __init__(self, repo: CaseRepository, ingestion_port: IngestionPort):
        self.repo = repo
        self.ingestion_port = ingestion_port
        
    async def upload_evidence(self, case_id: str, files: List[UploadFile]):
        results = []
        for file in files:
            if not file.filename.endswith(".csv"):
                results.append({"filename": file.filename, "status": "error", "message": "Must be a CSV file"})
                continue
            # Read file (stubbed out for now)
            results.append({"filename": file.filename, "status": "processed"})
        
        self.repo.set_status(case_id, CaseStatus.EVIDENCE_UPLOADED)
        return results
""")
