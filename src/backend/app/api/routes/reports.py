from fastapi import APIRouter, HTTPException

from .cases import repo

router = APIRouter()

@router.get("/{case_id}/report")
def get_report(case_id: str, format: str = "json"):
    case = repo.get_case(case_id)
    if not case:
        raise HTTPException(status_code=404, detail={"code": "CASE_NOT_FOUND", "message": "Case not found"})
    
    result = repo.get_result(case_id)
    if not result:
        raise HTTPException(status_code=404, detail={"code": "RESULT_NOT_READY", "message": "Result not ready"})
    
    return {"case_id": case_id, "markdown": "# Case Report\nThis is a generated report."}
