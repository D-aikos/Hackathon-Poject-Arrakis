from abc import ABC, abstractmethod
from typing import List

from src.backend.app.schemas.gemini import GeminiAnalysis
from src.backend.app.schemas.evidence import EvidenceRecord
from src.backend.app.schemas.graph import Entity, Relationship
from src.backend.app.schemas.package import EvidencePackage


class IngestionPort(ABC):
    @abstractmethod
    def parse_file(self, content: bytes, filename: str) -> List[EvidenceRecord]:
        pass

class GraphBuilderPort(ABC):
    @abstractmethod
    def build_graph(self, evidence: List[EvidenceRecord]) -> tuple[List[Entity], List[Relationship]]:
        pass

class GeminiAgentPort(ABC):
    @abstractmethod
    async def analyze(self, package: "EvidencePackage") -> GeminiAnalysis:
        pass
