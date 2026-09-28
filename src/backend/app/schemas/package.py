from datetime import datetime
from typing import Any, List
from pydantic import BaseModel
from .common import DetectedType, EvidenceType
from .graph import Entity, Relationship
from .investigation import Signal

class FileSummary(BaseModel):
    filename: str
    detected_type: DetectedType
    record_count: int

class CompactEvidence(BaseModel):
    id: str
    type: EvidenceType
    ts: datetime | None = None
    src: str
    attrs: dict[str, Any]

class EvidencePackage(BaseModel):
    case_id: str
    case_name: str
    case_description: str | None = None
    files: List[FileSummary]
    entities: List[Entity]
    direct_relationships: List[Relationship]
    signals: List[Signal]
    evidence: List[CompactEvidence]
    stats: dict[str, int] = {}
