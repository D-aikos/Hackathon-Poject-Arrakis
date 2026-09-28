import threading
from typing import Dict, List, Optional

from src.backend.app.models.case import CaseModel
from src.backend.app.schemas.evidence import EvidenceRecord
from src.backend.app.schemas.investigation import InvestigationResult

from .repository import CaseRepository


class InMemoryCaseRepository(CaseRepository):
    def __init__(self):
        self.lock = threading.Lock()
        self._cases: Dict[str, CaseModel] = {}
        self._records: Dict[str, List[EvidenceRecord]] = {}
        self._results: Dict[str, InvestigationResult] = {}

    def create_case(self, case: CaseModel) -> CaseModel:
        with self.lock:
            self._cases[case.case_id] = case
            self._records[case.case_id] = []
            return case

    def get_case(self, case_id: str) -> Optional[CaseModel]:
        with self.lock:
            return self._cases.get(case_id)

    def list_cases(self) -> List[CaseModel]:
        with self.lock:
            return list(self._cases.values())

    def set_status(self, case_id: str, status: str):
        with self.lock:
            if case_id in self._cases:
                self._cases[case_id].status = status

    def update_job_state(self, case_id: str, job_state):
        with self.lock:
            if case_id in self._cases:
                self._cases[case_id].job_state = job_state

    def save_records(self, case_id: str, records: List[EvidenceRecord]):
        with self.lock:
            if case_id in self._records:
                self._records[case_id].extend(records)

    def get_records(self, case_id: str) -> List[EvidenceRecord]:
        with self.lock:
            return self._records.get(case_id, [])

    def save_result(self, case_id: str, result: InvestigationResult):
        with self.lock:
            self._results[case_id] = result

    def get_result(self, case_id: str) -> Optional[InvestigationResult]:
        with self.lock:
            return self._results.get(case_id)
