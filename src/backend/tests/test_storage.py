from src.backend.app.storage.memory import InMemoryCaseRepository
from src.backend.app.models.case import CaseModel
from src.backend.app.schemas.common import CaseStatus
import datetime
import uuid

def test_memory_repo():
    repo = InMemoryCaseRepository()
    c = CaseModel(
        case_id="123",
        name="test",
        status=CaseStatus.CREATED,
        created_at=datetime.datetime.utcnow()
    )
    repo.create_case(c)
    assert len(repo.list_cases()) == 1
    assert repo.get_case("123").name == "test"
    repo.set_status("123", CaseStatus.PROCESSING)
    assert repo.get_case("123").status == CaseStatus.PROCESSING
