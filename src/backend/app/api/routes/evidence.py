from typing import List

from fastapi import APIRouter, File, HTTPException, UploadFile
from src.backend.app.schemas.common import CaseStatus

from .cases import repo

router = APIRouter()

@router.post("/{case_id}/evidence")
async def upload_evidence(case_id: str, files: List[UploadFile] = File(...)):
    case = repo.get_case(case_id)
    if not case:
        raise HTTPException(status_code=404, detail={"code": "CASE_NOT_FOUND", "message": "Case not found"})
    
    # Validation and ingest logic would go here via IngestionPort.
    repo.set_status(case_id, CaseStatus.EVIDENCE_UPLOADED)
    return {"files": [{"filename": f.filename, "status": "processed"} for f in files]}

@router.get("/{case_id}/evidence")
def get_evidence(case_id: str):
    if not repo.get_case(case_id):
        raise HTTPException(status_code=404, detail={"code": "CASE_NOT_FOUND", "message": "Case not found"})
    return repo.get_records(case_id)
