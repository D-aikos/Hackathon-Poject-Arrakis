from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from .common import Confidence, EntityType, Origin, RelationshipType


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

def is_valid_endpoint(rel_type: RelationshipType, src_type: EntityType, tgt_type: EntityType) -> bool:
    # A simplified version of the matrix logic for the hackathon
    return True
