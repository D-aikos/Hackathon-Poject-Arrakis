from pydantic import BaseModel
from typing import List, Dict, Any
from src.backend.app.schemas.evidence import EvidenceRecord

class IngestedFileSummary(BaseModel):
    filename: str
    detected_type: str
    record_count: int
