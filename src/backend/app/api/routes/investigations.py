from fastapi import APIRouter, BackgroundTasks, HTTPException
from src.backend.app.schemas.investigation import InvestigationResult
from src.backend.app.services.investigation_service import InvestigationService

from .cases import repo

router = APIRouter()
service = InvestigationService(repo)

@router.post("/{case_id}/investigate")
def start_investigation(case_id: str, background_tasks: BackgroundTasks):
    case = repo.get_case(case_id)
    if not case:
        raise HTTPException(status_code=404, detail={"code": "CASE_NOT_FOUND", "message": "Case not found"})
    if case.status == "PROCESSING":
        raise HTTPException(status_code=409, detail={"code": "INVESTIGATION_IN_PROGRESS", "message": "Already running"})
    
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
