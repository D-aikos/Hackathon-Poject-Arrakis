from typing import Any
from datetime import datetime
from pydantic import BaseModel, Field
from .common import EntityType, RelationshipType, Confidence, Origin

class Entity(BaseModel):
    id: str
    type: EntityType
    value: str
    display_name: str | None = None
    attributes: dict[str, Any] = {}
    evidence_ids: list[str] = []

class Relationship(BaseModel):
    id: str
    source_entity_id: str
    target_entity_id: str
    relationship_type: RelationshipType
    confidence: Confidence
    evidence_ids: list[str] = Field(min_length=1)
    first_observed: datetime | None = None
    last_observed: datetime | None = None
    origin: Origin
    rationale: str | None = None
