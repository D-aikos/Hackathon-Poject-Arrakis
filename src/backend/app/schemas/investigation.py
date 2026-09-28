from typing import Any, Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field
from .graph import Entity, Relationship

class TimelineEvent(BaseModel):
    timestamp: datetime
    description: str
    evidence_ids: List[str]

class FraudPattern(BaseModel):
    pattern_name: str
    description: str
    confidence: float = Field(ge=0.0, le=1.0)

class InvestigationHierarchy(BaseModel):
    coordinator_entity_ids: List[str] = Field(default_factory=list)
    mule_entity_ids: List[str] = Field(default_factory=list)
    victim_entity_ids: List[str] = Field(default_factory=list)

class Finding(BaseModel):
    id: str
    title: str
    description: str
    evidence_ids: List[str]
    confidence: float = Field(ge=0.0, le=1.0)
    severity: str

class Recommendation(BaseModel):
    id: str
    action: str
    rationale: str
    evidence_ids: List[str]
    priority: str

class InvestigationResult(BaseModel):
    case_id: str
    summary: str
    entities: List[Entity]
    relationships: List[Relationship]
    fraud_pattern: Optional[FraudPattern] = None
    hierarchy: Optional[InvestigationHierarchy] = None
    timeline: List[TimelineEvent] = Field(default_factory=list)
    findings: List[Finding] = Field(default_factory=list)
    recommendations: List[Recommendation] = Field(default_factory=list)
