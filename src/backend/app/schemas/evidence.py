from typing import Any, Dict, Optional
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum

class EvidenceType(str, Enum):
    TRANSACTION = "TRANSACTION"
    CALL = "CALL"
    SIM = "SIM"
    DEVICE = "DEVICE"
    PERSON = "PERSON"
    IP = "IP"
    LOCATION = "LOCATION"
    UNKNOWN = "UNKNOWN"

class EvidenceRecord(BaseModel):
    evidence_id: str
    source_file: str
    source_row: Optional[int] = None
    type: EvidenceType
    timestamp: Optional[datetime] = None
    attributes: Dict[str, Any] = Field(default_factory=dict)
    raw: str
