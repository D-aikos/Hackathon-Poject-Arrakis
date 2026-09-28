from typing import List

from fastapi import APIRouter, File, HTTPException, UploadFile
from src.backend.app.core.config import settings
from src.backend.app.schemas.common import CaseStatus

from .cases import repo

router = APIRouter()

@router.post("/{case_id}/evidence", summary="Upload evidence files")
async def upload_evidence(case_id: str, files: List[UploadFile] = File(...)):
    case = repo.get_case(case_id)
    if not case:
        raise HTTPException(status_code=404, detail={"code": "CASE_NOT_FOUND", "message": "Case not found"})
    
    results = []
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    for file in files:
        if not file.filename.endswith(".csv"):
            results.append({"filename": file.filename, "status": "error", "message": "Must be a CSV file"})
            continue
        
        file.file.seek(0, 2)
        size = file.file.tell()
        file.file.seek(0)
        
        if size == 0:
            results.append({"filename": file.filename, "status": "error", "message": "File is empty"})
            continue
        if size > max_bytes:
            results.append({"filename": file.filename, "status": "error", "message": "File exceeds max upload size"})
            continue
            
        results.append({"filename": file.filename, "status": "processed"})
        
    repo.set_status(case_id, CaseStatus.EVIDENCE_UPLOADED)
    return {"files": results}

@router.get("/{case_id}/evidence", summary="Get all evidence")
def get_evidence(case_id: str):
    if not repo.get_case(case_id):
        raise HTTPException(status_code=404, detail={"code": "CASE_NOT_FOUND", "message": "Case not found"})
    return repo.get_records(case_id)

@router.get("/{case_id}/evidence/{evidence_id}", summary="Get specific evidence record")
def get_evidence_record(case_id: str, evidence_id: str):
    if not repo.get_case(case_id):
        raise HTTPException(status_code=404, detail={"code": "CASE_NOT_FOUND", "message": "Case not found"})
    
    records = repo.get_records(case_id)
    for r in records:
        if r.evidence_id == evidence_id:
            return r
    raise HTTPException(status_code=404, detail={"code": "EVIDENCE_NOT_FOUND", "message": "Evidence not found"})

@router.delete("/{case_id}/evidence/{filename}", summary="Delete uploaded file")
def delete_evidence_file(case_id: str, filename: str):
    if not repo.get_case(case_id):
        raise HTTPException(status_code=404, detail={"code": "CASE_NOT_FOUND", "message": "Case not found"})
    # Stub implementation for file deletion
    return {"message": f"Deleted {filename}"}
