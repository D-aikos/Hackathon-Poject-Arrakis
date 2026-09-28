from typing import Optional

from fastapi import APIRouter, Header, HTTPException

from .cases import repo

router = APIRouter()

@router.get("/{case_id}/report", summary="Export case report")
def get_report(case_id: str, format: str = "json", accept: Optional[str] = Header(None)):
    case = repo.get_case(case_id)
    if not case:
        raise HTTPException(status_code=404, detail={"code": "CASE_NOT_FOUND", "message": "Case not found"})
    
    result = repo.get_result(case_id)
    if not result:
        raise HTTPException(status_code=404, detail={"code": "RESULT_NOT_READY", "message": "Result not ready"})
    
    fmt = format.lower()
    if accept and "application/pdf" in accept:
        fmt = "pdf"
        
    if fmt == "markdown":
        return {"markdown": "# Report\nStub"}
    elif fmt == "pdf":
        return {"pdf": "base64stub"}
    
    return {"case_id": case_id, "format": "json"}
