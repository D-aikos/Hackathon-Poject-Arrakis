from pydantic import BaseModel
from typing import List
from src.backend.app.schemas.graph import Entity, Relationship

class EvidenceGraph(BaseModel):
    entities: List[Entity]
    relationships: List[Relationship]
