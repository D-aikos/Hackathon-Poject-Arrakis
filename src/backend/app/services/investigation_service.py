import asyncio
import datetime

from fastapi import BackgroundTasks
from src.backend.app.core.config import settings
from src.backend.app.models.case import CaseJobState, JobStep
from src.backend.app.schemas.common import CaseStatus, StepState
from src.backend.app.storage.repository import CaseRepository


class InvestigationService:
    def __init__(self, repo: CaseRepository):
        self.repo = repo

    def start_investigation(self, case_id: str, background_tasks: BackgroundTasks):
        job_state = CaseJobState(
            started_at=datetime.datetime.utcnow(),
            steps=[
                JobStep(key="FILES_PROCESSED", label="Evidence files processed", state=StepState.PENDING),
                JobStep(key="EVIDENCE_NORMALIZED", label="Evidence normalized", state=StepState.PENDING),
                JobStep(key="GRAPH_BUILT", label="Relationship graph constructed", state=StepState.PENDING),
                JobStep(key="CROSS_SOURCE_ANALYSIS", label="Cross-source analysis", state=StepState.PENDING),
                JobStep(key="BOB_INVESTIGATION", label="IBM Bob investigation", state=StepState.PENDING),
                JobStep(key="FINDINGS_GENERATED", label="Findings generated", state=StepState.PENDING),
                JobStep(key="BRIEF_GENERATED", label="Case brief generated", state=StepState.PENDING)
            ]
        )
        self.repo.update_job_state(case_id, job_state)
        self.repo.set_status(case_id, CaseStatus.PROCESSING)
        background_tasks.add_task(self._run_with_timeout, case_id)

    async def _run_with_timeout(self, case_id: str):
        try:
            await asyncio.wait_for(self._run(case_id), timeout=settings.BOB_TIMEOUT_SECONDS)
        except asyncio.TimeoutError:
            job_state = self.repo.get_case(case_id).job_state
            job_state.error = "Investigation timed out"
            self.repo.update_job_state(case_id, job_state)
            self.repo.set_status(case_id, CaseStatus.FAILED)

    async def _run(self, case_id: str):
        job_state = self.repo.get_case(case_id).job_state
        try:
            for step in job_state.steps:
                job_state.current_step = step.key
                step.state = StepState.RUNNING
                self.repo.update_job_state(case_id, job_state)
                await asyncio.sleep(0.1)
                step.state = StepState.DONE
                self.repo.update_job_state(case_id, job_state)
            
            job_state.finished_at = datetime.datetime.utcnow()
            self.repo.update_job_state(case_id, job_state)
            self.repo.set_status(case_id, CaseStatus.COMPLETED)
            
            from src.backend.app.schemas.investigation import (
                FraudPattern,
                InvestigationHierarchy,
                InvestigationMeta,
                InvestigationResult,
            )
            result = InvestigationResult(
                case_id=case_id,
                summary="Investigation Complete.",
                entities=[],
                relationships=[],
                fraud_pattern=FraudPattern(name="Pattern", description="Desc", confidence=1.0, indicators=[], evidence_ids=["ev_1"]),
                hierarchy=InvestigationHierarchy(nodes=[], coordinator_entity_ids=[]),
                timeline=[],
                findings=[],
                recommendations=[],
                limitations=[],
                meta=InvestigationMeta(schema_version="0.1.0", agent="BobMock", prompt_version="1.0", generated_at=datetime.datetime.utcnow())
            )
            self.repo.save_result(case_id, result)
        except Exception as e:
            job_state.error = str(e)
            self.repo.update_job_state(case_id, job_state)
            self.repo.set_status(case_id, CaseStatus.FAILED)
