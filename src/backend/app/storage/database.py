from typing import Dict, List

from src.backend.app.schemas.case import Case
from src.backend.app.schemas.evidence import EvidenceRecord
from src.backend.app.schemas.investigation import InvestigationResult


class Storage:
    def __init__(self):
        self.cases: Dict[str, Case] = {}
        self.evidence: Dict[str, List[EvidenceRecord]] = {}
        self.results: Dict[str, InvestigationResult] = {}

db = Storage()
