from typing import List

from fastapi import UploadFile
from src.backend.app.schemas.common import CaseStatus
from src.backend.app.services.ports import IngestionPort
from src.backend.app.storage.repository import CaseRepository


class EvidenceService:
    def __init__(self, repo: CaseRepository, ingestion_port: IngestionPort):
        self.repo = repo
        self.ingestion_port = ingestion_port
        
    async def upload_evidence(self, case_id: str, files: List[UploadFile]):
        results = []
        for file in files:
            if not file.filename.endswith(".csv"):
                results.append({"filename": file.filename, "status": "error", "message": "Must be a CSV file"})
                continue
            
            content = await file.read()
            records = self.ingestion_port.parse_file(content, file.filename)
            self.repo.save_records(case_id, records)
            
            results.append({"filename": file.filename, "status": "processed"})
        
        self.repo.set_status(case_id, CaseStatus.EVIDENCE_UPLOADED)
        return results
