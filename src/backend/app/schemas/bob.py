from datetime import datetime

from pydantic import BaseModel, Field

from .common import Basis, Confidence, Priority, RelationshipType, Severity
from .investigation import FraudPattern, InvestigationHierarchy


class BobInferredRelationship(BaseModel):
    source_entity_id: str
    target_entity_id: str
    relationship_type: RelationshipType
    confidence: Confidence
    evidence_ids: list[str] = Field(min_length=1)
    rationale: str

class BobFinding(BaseModel):
    title: str
    description: str
    basis: Basis
    confidence: Confidence
    severity: Severity
    entity_ids: list[str] = []
    evidence_ids: list[str] = Field(min_length=1)
    uncertainty_note: str | None = None

class BobTimelineEvent(BaseModel):
    timestamp: datetime
    event_type: str
    description: str
    entity_ids: list[str] = []
    evidence_ids: list[str] = Field(min_length=1)

class BobRecommendation(BaseModel):
    action: str
    rationale: str
    evidence_ids: list[str] = Field(min_length=1)
    priority: Priority

class BobAnalysis(BaseModel):
    summary: str
    fraud_pattern: FraudPattern
    inferred_relationships: list[BobInferredRelationship]
    hierarchy: InvestigationHierarchy
    timeline: list[BobTimelineEvent]
    findings: list[BobFinding]
    recommendations: list[BobRecommendation]
    limitations: list[str] = []
