from fastapi import APIRouter, BackgroundTasks, HTTPException
from src.backend.app.schemas.investigation import InvestigationResult
from src.backend.app.services.investigation_service import InvestigationService

from .cases import repo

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
    
    from src.backend.app.graph.explain import explain_relationship as do_explain
    
    records = repo.get_records(case_id)
    # mock signals for now
    signals = []
    
    explanation = do_explain(relationship_id, result.entities, result.relationships, records, signals)
    
    if not explanation:
        raise HTTPException(status_code=404, detail={"code": "RELATIONSHIP_NOT_FOUND", "message": "Relationship not found"})
        
    return explanation
            
    raise HTTPException(status_code=404, detail={"code": "RELATIONSHIP_NOT_FOUND", "message": "Relationship not found"})
