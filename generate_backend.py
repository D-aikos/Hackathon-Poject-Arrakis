import os

def create_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

# Requirements & Config
create_file("src/backend/requirements.txt", """fastapi
uvicorn[standard]
pydantic>=2.0
pydantic-settings
pandas
python-multipart
httpx
""")

create_file("src/backend/requirements-dev.txt", """pytest
pytest-asyncio
ruff
mypy
respx
""")

create_file("src/backend/pytest.ini", """[pytest]
asyncio_mode = auto
testpaths = tests
""")

create_file("src/backend/ruff.toml", """[lint]
select = ["E", "F", "I"]
ignore = []
""")

create_file("src/.env.example", """GEMINI_MODE=mock
GEMINI_API_URL=
GEMINI_API_KEY=
GEMINI_MODEL=
GEMINI_TIMEOUT_SECONDS=90
GEMINI_MAX_RETRIES=2
GEMINI_MAX_EVIDENCE_RECORDS=800
MAX_UPLOAD_MB=10
MAX_ROWS_PER_FILE=50000
DATA_DIR=./.data
CORS_ORIGINS=*
LOG_LEVEL=INFO
DEMO_MODE=false
""")

# Core
create_file("src/backend/app/core/config.py", """from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    GEMINI_MODE: str = "mock"
    GEMINI_API_URL: str = ""
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = ""
    GEMINI_TIMEOUT_SECONDS: int = 90
    GEMINI_MAX_RETRIES: int = 2
    GEMINI_MAX_EVIDENCE_RECORDS: int = 800
    MAX_UPLOAD_MB: int = 10
    MAX_ROWS_PER_FILE: int = 50000
    DATA_DIR: str = "./.data"
    CORS_ORIGINS: str = "*"
    LOG_LEVEL: str = "INFO"
    DEMO_MODE: bool = False

    class Config:
        env_file = ".env"

settings = Settings()
""")

create_file("src/backend/app/core/logging.py", """import logging
from .config import settings

class RedactingFilter(logging.Filter):
    def filter(self, record):
        if isinstance(record.msg, str) and settings.GEMINI_API_KEY:
            record.msg = record.msg.replace(settings.GEMINI_API_KEY, "***REDACTED***")
        return True

def setup_logging():
    logger = logging.getLogger()
    logger.setLevel(settings.LOG_LEVEL)
    handler = logging.StreamHandler()
    handler.addFilter(RedactingFilter())
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)
""")

create_file("src/backend/app/core/errors.py", """from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

def error_envelope(code: str, message: str, details: dict = None):
    return {"error": {"code": code, "message": message, "details": details or {}}}

async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    code_map = {
        400: "INVALID_REQUEST",
        404: "NOT_FOUND",
        409: "CONFLICT",
        500: "INTERNAL_ERROR"
    }
    code = code_map.get(exc.status_code, "UNKNOWN_ERROR")
    if isinstance(exc.detail, dict) and "code" in exc.detail:
        code = exc.detail["code"]
        message = exc.detail.get("message", "An error occurred")
    else:
        message = str(exc.detail)
    return JSONResponse(status_code=exc.status_code, content=error_envelope(code, message))

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=400,
        content=error_envelope("INVALID_REQUEST", "Request validation failed", {"errors": exc.errors()})
    )
""")

# Models
create_file("src/backend/app/models/case.py", """from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel
from src.backend.app.schemas.common import CaseStatus, StepState

class JobStep(BaseModel):
    key: str
    label: str
    state: StepState

class CaseJobState(BaseModel):
    current_step: Optional[str] = None
    steps: List[JobStep] = []
    error: Optional[str] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None

class CaseModel(BaseModel):
    case_id: str
    name: str
    description: Optional[str] = None
    status: CaseStatus
    created_at: datetime
    job_state: Optional[CaseJobState] = None
""")

# Storage
create_file("src/backend/app/storage/repository.py", """from abc import ABC, abstractmethod
from typing import List, Optional
from src.backend.app.models.case import CaseModel
from src.backend.app.schemas.evidence import EvidenceRecord
from src.backend.app.schemas.investigation import InvestigationResult

class CaseRepository(ABC):
    @abstractmethod
    def create_case(self, case: CaseModel) -> CaseModel: pass
    
    @abstractmethod
    def get_case(self, case_id: str) -> Optional[CaseModel]: pass
    
    @abstractmethod
    def list_cases(self) -> List[CaseModel]: pass
    
    @abstractmethod
    def set_status(self, case_id: str, status: str): pass

    @abstractmethod
    def update_job_state(self, case_id: str, job_state): pass

    @abstractmethod
    def save_records(self, case_id: str, records: List[EvidenceRecord]): pass

    @abstractmethod
    def get_records(self, case_id: str) -> List[EvidenceRecord]: pass

    @abstractmethod
    def save_result(self, case_id: str, result: InvestigationResult): pass

    @abstractmethod
    def get_result(self, case_id: str) -> Optional[InvestigationResult]: pass
""")

create_file("src/backend/app/storage/memory.py", """import threading
from typing import List, Dict, Optional
from .repository import CaseRepository
from src.backend.app.models.case import CaseModel
from src.backend.app.schemas.evidence import EvidenceRecord
from src.backend.app.schemas.investigation import InvestigationResult

class InMemoryCaseRepository(CaseRepository):
    def __init__(self):
        self.lock = threading.Lock()
        self._cases: Dict[str, CaseModel] = {}
        self._records: Dict[str, List[EvidenceRecord]] = {}
        self._results: Dict[str, InvestigationResult] = {}

    def create_case(self, case: CaseModel) -> CaseModel:
        with self.lock:
            self._cases[case.case_id] = case
            self._records[case.case_id] = []
            return case

    def get_case(self, case_id: str) -> Optional[CaseModel]:
        with self.lock:
            return self._cases.get(case_id)

    def list_cases(self) -> List[CaseModel]:
        with self.lock:
            return list(self._cases.values())

    def set_status(self, case_id: str, status: str):
        with self.lock:
            if case_id in self._cases:
                self._cases[case_id].status = status

    def update_job_state(self, case_id: str, job_state):
        with self.lock:
            if case_id in self._cases:
                self._cases[case_id].job_state = job_state

    def save_records(self, case_id: str, records: List[EvidenceRecord]):
        with self.lock:
            if case_id in self._records:
                self._records[case_id].extend(records)

    def get_records(self, case_id: str) -> List[EvidenceRecord]:
        with self.lock:
            return self._records.get(case_id, [])

    def save_result(self, case_id: str, result: InvestigationResult):
        with self.lock:
            self._results[case_id] = result

    def get_result(self, case_id: str) -> Optional[InvestigationResult]:
        with self.lock:
            return self._results.get(case_id)
""")

# Routes
create_file("src/backend/app/api/routes/cases.py", """from fastapi import APIRouter, HTTPException
from typing import List
from src.backend.app.models.case import CaseModel
from src.backend.app.schemas.case import Case
from src.backend.app.storage.memory import InMemoryCaseRepository
import uuid
from datetime import datetime
from src.backend.app.schemas.common import CaseStatus

router = APIRouter()
# We will use a singleton repo injected via dependency or module level for now
repo = InMemoryCaseRepository()

@router.post("/", response_model=CaseModel, status_code=201)
def create_case(name: str, description: str = None):
    case = CaseModel(
        case_id=f"CASE-{uuid.uuid4().hex[:8].upper()}",
        name=name,
        description=description,
        status=CaseStatus.CREATED,
        created_at=datetime.utcnow()
    )
    return repo.create_case(case)

@router.get("/", response_model=List[CaseModel])
def list_cases():
    return repo.list_cases()

@router.get("/{case_id}", response_model=CaseModel)
def get_case(case_id: str):
    case = repo.get_case(case_id)
    if not case:
        raise HTTPException(status_code=404, detail={"code": "CASE_NOT_FOUND", "message": f"Case {case_id} not found"})
    return case
""")

create_file("src/backend/app/api/routes/evidence.py", """from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
from .cases import repo
from src.backend.app.schemas.common import CaseStatus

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
""")

create_file("src/backend/app/api/routes/investigations.py", """from fastapi import APIRouter, HTTPException, BackgroundTasks
from .cases import repo
from src.backend.app.schemas.investigation import InvestigationResult
from src.backend.app.services.investigation_service import InvestigationService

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
""")

create_file("src/backend/app/api/routes/reports.py", """from fastapi import APIRouter, HTTPException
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
    
    return {"case_id": case_id, "markdown": "# Case Report\\nThis is a generated report."}
""")

# Re-write main.py
create_file("src/backend/app/main.py", """from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.backend.app.core.config import settings
from src.backend.app.core.logging import setup_logging
from src.backend.app.core.errors import http_exception_handler, validation_exception_handler

from src.backend.app.api.routes import cases, evidence, investigations, reports

setup_logging()

app = FastAPI(title="FraudGraph API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)

app.include_router(cases.router, prefix="/api/cases", tags=["cases"])
app.include_router(evidence.router, prefix="/api/cases", tags=["evidence"])
app.include_router(investigations.router, prefix="/api/cases", tags=["investigations"])
app.include_router(reports.router, prefix="/api/cases", tags=["reports"])

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "version": "1.0.0",
        "schema_version": "0.1.0",
        "gemini_mode": settings.GEMINI_MODE
    }
""")

create_file("src/backend/app/services/investigation_service.py", """from fastapi import BackgroundTasks
from src.backend.app.storage.repository import CaseRepository
from src.backend.app.models.case import CaseJobState, JobStep
from src.backend.app.schemas.common import StepState, CaseStatus
import datetime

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
        background_tasks.add_task(self._run, case_id)

    async def _run(self, case_id: str):
        job_state = self.repo.get_case(case_id).job_state
        try:
            for step in job_state.steps:
                job_state.current_step = step.key
                step.state = StepState.RUNNING
                self.repo.update_job_state(case_id, job_state)
                
                # Mock execution
                import asyncio
                await asyncio.sleep(0.5)
                
                step.state = StepState.DONE
                self.repo.update_job_state(case_id, job_state)
            
            job_state.finished_at = datetime.datetime.utcnow()
            self.repo.update_job_state(case_id, job_state)
            self.repo.set_status(case_id, CaseStatus.COMPLETED)
            
            # Save stub result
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
""")

print("Backend generation complete.")
