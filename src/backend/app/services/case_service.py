import uuid
from datetime import datetime

from src.backend.app.models.case import CaseModel
from src.backend.app.schemas.common import CaseStatus
from src.backend.app.storage.repository import CaseRepository


class CaseService:
    def __init__(self, repo: CaseRepository):
        self.repo = repo
        
    def create_case(self, name: str, description: str = None) -> CaseModel:
        case = CaseModel(
            case_id=f"CASE-{uuid.uuid4().hex[:8].upper()}",
            name=name,
            description=description,
            status=CaseStatus.CREATED,
            created_at=datetime.utcnow()
        )
        return self.repo.create_case(case)
        
    def get_case(self, case_id: str) -> CaseModel:
        return self.repo.get_case(case_id)
        
    def list_cases(self):
        return self.repo.list_cases()
