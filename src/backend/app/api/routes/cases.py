from fastapi import APIRouter, BackgroundTasks, UploadFile, File, HTTPException
from typing import List
from src.backend.app.schemas.case import Case
from src.backend.app.schemas.investigation import InvestigationResult
from src.backend.app.services.investigation_service import InvestigationService
from src.backend.app.storage.database import db

router = APIRouter()
service = InvestigationService()

@router.post("/", response_model=Case)
def create_case(name: str, description: str = None):
    return service.create_case(name, description)

@router.get("/", response_model=List[Case])
def list_cases():
    return list(db.cases.values())

@router.get("/{case_id}", response_model=Case)
def get_case(case_id: str):
    if case_id not in db.cases:
        raise HTTPException(status_code=404, detail="Case not found")
    return db.cases[case_id]

@router.post("/{case_id}/evidence")
async def upload_evidence(case_id: str, file: UploadFile = File(...)):
    if case_id not in db.cases:
        raise HTTPException(status_code=404, detail="Case not found")
    content = await file.read()
    service.add_evidence(case_id, content, file.filename)
    return {"status": "ok"}

@router.post("/{case_id}/investigate")
def start_investigation(case_id: str, background_tasks: BackgroundTasks):
    if case_id not in db.cases:
        raise HTTPException(status_code=404, detail="Case not found")
    service.start_investigation(case_id, background_tasks)
    return {"status": "started"}

@router.get("/{case_id}/status")
def get_status(case_id: str):
    if case_id not in db.cases:
        raise HTTPException(status_code=404, detail="Case not found")
    return {"status": db.cases[case_id].status}

@router.get("/{case_id}/result", response_model=InvestigationResult)
def get_result(case_id: str):
    if case_id not in db.results:
        raise HTTPException(status_code=404, detail="Result not found")
    return db.results[case_id]
