from datetime import datetime

from pydantic import BaseModel, Field

from .common import Basis, Confidence, Priority, Role, Severity
from .graph import Entity, Relationship
from .evidence import EvidenceRecord


class TimelineEvent(BaseModel):
    id: str
    timestamp: datetime
    event_type: str
    description: str
    entity_ids: list[str] = []
    evidence_ids: list[str] = Field(min_length=1)

class FraudPattern(BaseModel):
    name: str
    description: str
    confidence: Confidence
    indicators: list[str]
    evidence_ids: list[str] = Field(min_length=1)

class HierarchyNode(BaseModel):
    entity_id: str
    role: Role
    parent_entity_id: str | None = None
    confidence: Confidence
    rationale: str
    evidence_ids: list[str] = Field(min_length=1)

class InvestigationHierarchy(BaseModel):
    nodes: list[HierarchyNode]
    coordinator_entity_ids: list[str] = []

class Finding(BaseModel):
    id: str
    title: str
    description: str
    basis: Basis
    confidence: Confidence
    severity: Severity
    entity_ids: list[str] = []
    evidence_ids: list[str] = Field(min_length=1)
    uncertainty_note: str | None = None

class Recommendation(BaseModel):
    id: str
    action: str
    rationale: str
    evidence_ids: list[str] = Field(min_length=1)
    priority: Priority

class Signal(BaseModel):
    id: str
    signal_type: str
    description: str
    entity_ids: list[str]
    evidence_ids: list[str] = Field(min_length=1)
    metrics: dict[str, float | int | str] = {}

class InvestigationMeta(BaseModel):
    schema_version: str
    agent: str
    prompt_version: str
    generated_at: datetime
    degraded: bool = False
    warnings: list[str] = []
    dropped_items: dict[str, int] = {}
    timings_ms: dict[str, int] = {}

class InvestigationResult(BaseModel):
    case_id: str
    summary: str
    entities: list[Entity]
    relationships: list[Relationship]
    fraud_pattern: FraudPattern
    hierarchy: InvestigationHierarchy
    timeline: list[TimelineEvent]
    findings: list[Finding]
    recommendations: list[Recommendation]
    signals: list[Signal] = []
    limitations: list[str] = []
    meta: InvestigationMeta
    evidence: list[EvidenceRecord] = []
