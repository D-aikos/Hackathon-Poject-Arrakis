from datetime import datetime
from typing import List, Optional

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
