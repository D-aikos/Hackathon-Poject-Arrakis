from typing import List
from src.backend.app.services.ports import BobAgentPort
from src.backend.app.schemas.bob import BobAnalysis
from src.backend.app.schemas.investigation import FraudPattern, InvestigationHierarchy
from src.backend.app.schemas.graph import Entity, Relationship

class MockBobAgent(BobAgentPort):
    async def analyze(self, entities: List[Entity], relationships: List[Relationship]) -> BobAnalysis:
        ev_ids = []
        for e in entities:
            ev_ids.extend(e.evidence_ids)
        for r in relationships:
            ev_ids.extend(r.evidence_ids)
        
        fallback_ev = ev_ids[0] if ev_ids else "NO_EVIDENCE"

        return BobAnalysis(
            summary="Mock analysis returned by fallback agent.",
            fraud_pattern=FraudPattern(
                name="OTHER",
                description="Mock fallback description.",
                confidence=0.5,
                indicators=[],
                evidence_ids=[fallback_ev]
            ),
            inferred_relationships=[],
            hierarchy=InvestigationHierarchy(nodes=[], coordinator_entity_ids=[]),
            timeline=[],
            findings=[],
            recommendations=[],
            limitations=["Mock agent in use."]
        )
