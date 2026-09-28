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
    matrix = {
        RelationshipType.TRANSFERRED_TO: (EntityType.ACCOUNT, EntityType.ACCOUNT),
        RelationshipType.CALLED: (EntityType.PHONE, EntityType.PHONE),
        RelationshipType.ACCESSED: (EntityType.DEVICE, EntityType.ACCOUNT),
        RelationshipType.USED_IP: (EntityType.DEVICE, EntityType.IP),
        RelationshipType.ASSOCIATED_WITH: (EntityType.PHONE, EntityType.PERSON),
        RelationshipType.OWNS: (EntityType.PERSON, EntityType.ACCOUNT),
        RelationshipType.OBSERVED_AT: ((EntityType.PHONE, EntityType.DEVICE), EntityType.LOCATION),
        RelationshipType.HAS_UPI: (EntityType.ACCOUNT, EntityType.UPI_ID),
        RelationshipType.HAS_NUMBER: (EntityType.SIM, EntityType.PHONE),
        RelationshipType.REGISTERED_TO: (EntityType.SIM, EntityType.PERSON),
    }
    if rel_type not in matrix:
        return False
    valid_src, valid_tgt = matrix[rel_type]
    
    src_ok = src_type in valid_src if isinstance(valid_src, tuple) else src_type == valid_src
    tgt_ok = tgt_type in valid_tgt if isinstance(valid_tgt, tuple) else tgt_type == valid_tgt
    
    return src_ok and tgt_ok
