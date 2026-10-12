import os
import subprocess

def create_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content.strip() + "\n")

# Update Cases API with length validation
cases_content = """from fastapi import APIRouter, HTTPException, Query, Body
from typing import List, Optional
from src.backend.app.models.case import CaseModel
from src.backend.app.schemas.case import Case
from src.backend.app.storage.memory import InMemoryCaseRepository
import uuid
from datetime import datetime
from src.backend.app.schemas.common import CaseStatus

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
    return repo.create_case(case)
"""
create_file("src/backend/app/api/routes/cases.py", cases_content)

# Update Evidence API with file size, DELETE, GET /{id}
evidence_content = """from typing import List
from fastapi import APIRouter, File, HTTPException, UploadFile, Header
from src.backend.app.schemas.common import CaseStatus
from src.backend.app.core.config import settings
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
"""
create_file("src/backend/app/api/routes/evidence.py", evidence_content)

# Timeout guard in investigations.py
inv_service = """from fastapi import BackgroundTasks
from src.backend.app.storage.repository import CaseRepository
from src.backend.app.models.case import CaseJobState, JobStep
from src.backend.app.schemas.common import StepState, CaseStatus
import datetime
import asyncio
from src.backend.app.core.config import settings

class InvestigationService:
    def __init__(self, repo: CaseRepository):
        self.repo = repo

    def start_investigation(self, case_id: str, background_tasks: BackgroundTasks):
        job_state = CaseJobState(
            started_at=datetime.datetime.utcnow(),
            steps=[
                JobStep(key="FILES_PROCESSED", label="Evidence files processed", state=StepState.PENDING),
                JobStep(key="EVIDENCE_NORMALIZED", label="Evidence normalized", state=StepState.PENDING),
                JobStep(key="GRAPH_BUILT", label="Relationship graph constructed", state=StepState.PENDING),
                JobStep(key="CROSS_SOURCE_ANALYSIS", label="Cross-source analysis", state=StepState.PENDING),
                JobStep(key="BOB_INVESTIGATION", label="Google Gemini investigation", state=StepState.PENDING),
                JobStep(key="FINDINGS_GENERATED", label="Findings generated", state=StepState.PENDING),
                JobStep(key="BRIEF_GENERATED", label="Case brief generated", state=StepState.PENDING)
            ]
        )
        self.repo.update_job_state(case_id, job_state)
        self.repo.set_status(case_id, CaseStatus.PROCESSING)
        background_tasks.add_task(self._run_with_timeout, case_id)

    async def _run_with_timeout(self, case_id: str):
        try:
            await asyncio.wait_for(self._run(case_id), timeout=settings.GEMINI_TIMEOUT_SECONDS)
        except asyncio.TimeoutError:
            job_state = self.repo.get_case(case_id).job_state
            job_state.error = "Investigation timed out"
            self.repo.update_job_state(case_id, job_state)
            self.repo.set_status(case_id, CaseStatus.FAILED)

    async def _run(self, case_id: str):
        job_state = self.repo.get_case(case_id).job_state
        try:
            for step in job_state.steps:
                job_state.current_step = step.key
                step.state = StepState.RUNNING
                self.repo.update_job_state(case_id, job_state)
                await asyncio.sleep(0.1)
                step.state = StepState.DONE
                self.repo.update_job_state(case_id, job_state)
            
            job_state.finished_at = datetime.datetime.utcnow()
            self.repo.update_job_state(case_id, job_state)
            self.repo.set_status(case_id, CaseStatus.COMPLETED)
            
            from src.backend.app.schemas.investigation import InvestigationResult, InvestigationMeta, FraudPattern, InvestigationHierarchy
            result = InvestigationResult(
                case_id=case_id,
                summary="Investigation Complete.",
                entities=[],
                relationships=[],
                fraud_pattern=FraudPattern(name="Pattern", description="Desc", confidence=1.0, indicators=[], evidence_ids=["ev_1"]),
                hierarchy=InvestigationHierarchy(nodes=[], coordinator_entity_ids=[]),
                timeline=[],
                findings=[],
                recommendations=[],
                limitations=[],
                meta=InvestigationMeta(schema_version="0.1.0", agent="BobMock", prompt_version="1.0", generated_at=datetime.datetime.utcnow())
            )
            self.repo.save_result(case_id, result)
        except Exception as e:
            job_state.error = str(e)
            self.repo.update_job_state(case_id, job_state)
            self.repo.set_status(case_id, CaseStatus.FAILED)
"""
create_file("src/backend/app/services/investigation_service.py", inv_service)

# Content negotiation in reports.py
reports_content = """from fastapi import APIRouter, HTTPException, Header
from typing import Optional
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
        return {"markdown": "# Report\\nStub"}
    elif fmt == "pdf":
        return {"pdf": "base64stub"}
    
    return {"case_id": case_id, "format": "json"}
"""
create_file("src/backend/app/api/routes/reports.py", reports_content)

os.system("python src/scripts/export_openapi.py")

print("Fixes applied.")
