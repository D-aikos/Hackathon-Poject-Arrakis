from typing import Any, Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field

class Entity(BaseModel):
    id: str
    type: str
    value: str
    attributes: Dict[str, Any] = Field(default_factory=dict)

class Relationship(BaseModel):
    id: str
    source_entity_id: str
    target_entity_id: str
    relationship_type: str
    confidence: float = Field(ge=0.0, le=1.0)
    evidence_ids: List[str]
    first_observed: Optional[datetime] = None
    last_observed: Optional[datetime] = None
