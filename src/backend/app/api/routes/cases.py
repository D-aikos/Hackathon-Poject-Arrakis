import uuid
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query
from src.backend.app.models.case import CaseModel
from src.backend.app.schemas.common import CaseStatus
from src.backend.app.storage.memory import InMemoryCaseRepository

router = APIRouter()
repo = InMemoryCaseRepository()

@router.post("/", response_model=CaseModel, status_code=201, summary="Create a new case")
def create_case(
    name: str = Query(..., min_length=1, max_length=120, description="Name of the case"),
    description: Optional[str] = Query(None, max_length=2000, description="Optional description")
):
    case = CaseModel(
        case_id=f"CASE-{uuid.uuid4().hex[:8].upper()}",
        name=name,
        description=description,
        status=CaseStatus.CREATED,
        created_at=datetime.utcnow()
    )
    return repo.create_case(case)

@router.get("/", response_model=List[CaseModel], summary="List all cases")
def list_cases():
    return repo.list_cases()

@router.get("/{case_id}", response_model=CaseModel, summary="Get a case by ID")
def get_case(case_id: str):
    case = repo.get_case(case_id)
    if not case:
        raise HTTPException(status_code=404, detail={"code": "CASE_NOT_FOUND", "message": f"Case {case_id} not found"})
    return case

@router.post("/demo", response_model=CaseModel, status_code=201, summary="Create demo case")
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
    repo.create_case(case)
    
    # Load demo evidence data
    import os
    from pathlib import Path
    from src.backend.app.ingestion.parser import CSVParser
    
    root_dir = Path(__file__).resolve().parent.parent.parent.parent
    demo_dir = root_dir / "src" / "demo-data" / "jamtara"
    if not demo_dir.exists():
        demo_dir = Path("src/demo-data/jamtara")
        
    if demo_dir.exists():
        parser = CSVParser()
        all_records = []
        for file_path in demo_dir.glob("*.csv"):
            with open(file_path, "rb") as f:
                content = f.read()
            records = parser.parse_file(content, file_path.name)
            all_records.extend(records)
        if all_records:
            repo.save_records(case.case_id, all_records)
            
    return case
