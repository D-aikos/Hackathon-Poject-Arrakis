from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from .common import EvidenceType


class EvidenceRecord(BaseModel):
    evidence_id: str
    source_file: str
    source_row: int = Field(ge=1)
    type: EvidenceType
    timestamp: datetime | None = None
    attributes: dict[str, Any]
    raw: dict[str, str]
