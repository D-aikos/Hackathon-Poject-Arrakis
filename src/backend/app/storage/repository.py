from abc import ABC, abstractmethod
from typing import List, Optional

from src.backend.app.models.case import CaseModel
from src.backend.app.schemas.evidence import EvidenceRecord
from src.backend.app.schemas.investigation import InvestigationResult


class CaseRepository(ABC):
    @abstractmethod
    def create_case(self, case: CaseModel) -> CaseModel: pass
    
    @abstractmethod
    def get_case(self, case_id: str) -> Optional[CaseModel]: pass
    
    @abstractmethod
    def list_cases(self) -> List[CaseModel]: pass
    
    @abstractmethod
    def set_status(self, case_id: str, status: str): pass

    @abstractmethod
    def update_job_state(self, case_id: str, job_state): pass

    @abstractmethod
    def save_records(self, case_id: str, records: List[EvidenceRecord]): pass

    @abstractmethod
    def get_records(self, case_id: str) -> List[EvidenceRecord]: pass

    @abstractmethod
    def save_result(self, case_id: str, result: InvestigationResult): pass

    @abstractmethod
    def get_result(self, case_id: str) -> Optional[InvestigationResult]: pass
