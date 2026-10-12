import asyncio
from typing import List

from src.backend.app.schemas.gemini import GeminiAnalysis
from src.backend.app.schemas.common import EvidenceType
from src.backend.app.schemas.evidence import EvidenceRecord
from src.backend.app.schemas.graph import Entity, Relationship
from src.backend.app.schemas.investigation import FraudPattern, InvestigationHierarchy
from src.backend.app.services.ports import GeminiAgentPort, GraphBuilderPort, IngestionPort


class StubIngestion(IngestionPort):
    def parse_file(self, content: bytes, filename: str) -> List[EvidenceRecord]:
        return [
            EvidenceRecord(
                evidence_id="ev_1",
                source_file=filename,
                source_row=1,
                type=EvidenceType.TRANSACTION,
                attributes={},
                raw={}
            )
        ]

class StubGraphBuilder(GraphBuilderPort):
    def build_graph(self, evidence: List[EvidenceRecord]) -> tuple[List[Entity], List[Relationship]]:
        return [], []

class StubGeminiAgent(GeminiAgentPort):
    async def analyze(self, entities: List[Entity], relationships: List[Relationship]) -> GeminiAnalysis:
        await asyncio.sleep(1)
        return GeminiAnalysis(
            summary="Mock analysis summary.",
            fraud_pattern=FraudPattern(name="Mock Pattern", description="Mock desc", confidence=0.9, indicators=[], evidence_ids=["ev_1"]),
            inferred_relationships=[],
            hierarchy=InvestigationHierarchy(nodes=[], coordinator_entity_ids=[]),
            timeline=[],
            findings=[],
            recommendations=[],
            limitations=[]
        )
