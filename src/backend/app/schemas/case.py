from typing import Optional
from datetime import datetime
from pydantic import BaseModel
from .common import CaseStatus

class Case(BaseModel):
    case_id: str
    name: str
    description: Optional[str] = None
    status: CaseStatus
    created_at: datetime
