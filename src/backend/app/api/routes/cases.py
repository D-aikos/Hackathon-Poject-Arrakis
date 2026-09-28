import uuid
from datetime import datetime
from typing import List

from fastapi import APIRouter, HTTPException
from src.backend.app.models.case import CaseModel
from src.backend.app.schemas.common import CaseStatus
from src.backend.app.storage.memory import InMemoryCaseRepository

router = APIRouter()
# We will use a singleton repo injected via dependency or module level for now
repo = InMemoryCaseRepository()

@router.post("/", response_model=CaseModel, status_code=201)
def create_case(name: str, description: str = None):
    case = CaseModel(
        case_id=f"CASE-{uuid.uuid4().hex[:8].upper()}",
        name=name,
        description=description,
        status=CaseStatus.CREATED,
        created_at=datetime.utcnow()
    )
    return repo.create_case(case)

@router.get("/", response_model=List[CaseModel])
def list_cases():
    return repo.list_cases()

@router.get("/{case_id}", response_model=CaseModel)
def get_case(case_id: str):
    case = repo.get_case(case_id)
    if not case:
        raise HTTPException(status_code=404, detail={"code": "CASE_NOT_FOUND", "message": f"Case {case_id} not found"})
    return case

@router.post("/demo", response_model=CaseModel, status_code=201)
def create_demo_case():
    from src.backend.app.core.config import settings
    if not settings.DEMO_MODE:
        raise HTTPException(status_code=400, detail={"code": "DEMO_DISABLED", "message": "Demo mode is disabled"})
    
    case = CaseModel(
        case_id=f"CASE-DEMO-{uuid.uuid4().hex[:4].upper()}",
        name="Jamtara Demo Case",
        description="Auto-generated demo case",
        status=CaseStatus.EVIDENCE_UPLOADED,
        created_at=datetime.utcnow()
    )
    return repo.create_case(case)
