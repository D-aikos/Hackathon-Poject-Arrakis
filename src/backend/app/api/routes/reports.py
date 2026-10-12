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
        
    records = repo.get_records(case_id) or []
    evidence_index = {ev.evidence_id: ev for ev in records}
    
    from src.backend.app.reporting.brief import BriefGenerator
    generator = BriefGenerator()
    markdown = generator.generate_markdown(case, result, evidence_index)
        
    if fmt == "markdown":
        return {"markdown": markdown}
    elif fmt == "pdf":
        return {"pdf": "base64stub_pdf_generation_not_implemented", "markdown": markdown}
    
    return {
        "case_id": case_id,
        "format": "json",
        "markdown": markdown,
        "report": result.model_dump()
    }
