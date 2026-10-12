from datetime import datetime

from pydantic import BaseModel, Field

from .common import Basis, Confidence, Priority, RelationshipType, Severity
from .investigation import FraudPattern, InvestigationHierarchy


class GeminiInferredRelationship(BaseModel):
    source_entity_id: str
    target_entity_id: str
    relationship_type: RelationshipType
    confidence: Confidence
    evidence_ids: list[str] = Field(min_length=1)
    rationale: str

class GeminiFinding(BaseModel):
    title: str
    description: str
    basis: Basis
    confidence: Confidence
    severity: Severity
    entity_ids: list[str] = []
    evidence_ids: list[str] = Field(min_length=1)
    uncertainty_note: str | None = None

class GeminiTimelineEvent(BaseModel):
    timestamp: datetime
    event_type: str
    description: str
    entity_ids: list[str] = []
    evidence_ids: list[str] = Field(min_length=1)

class GeminiRecommendation(BaseModel):
    action: str
    rationale: str
    evidence_ids: list[str] = Field(min_length=1)
    priority: Priority

class GeminiAnalysis(BaseModel):
    summary: str
    fraud_pattern: FraudPattern
    inferred_relationships: list[GeminiInferredRelationship]
    hierarchy: InvestigationHierarchy
    timeline: list[GeminiTimelineEvent]
    findings: list[GeminiFinding]
    recommendations: list[GeminiRecommendation]
    limitations: list[str] = []
