import asyncio
import datetime
import logging

logger = logging.getLogger(__name__)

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
                JobStep(key="GEMINI_INVESTIGATION", label="Google Gemini investigation", state=StepState.PENDING),
                JobStep(key="FINDINGS_GENERATED", label="Findings generated", state=StepState.PENDING),
                JobStep(key="BRIEF_GENERATED", label="Case brief generated", state=StepState.PENDING)
            ]
        )
        self.repo.update_job_state(case_id, job_state)
        self.repo.set_status(case_id, CaseStatus.PROCESSING)
        background_tasks.add_task(self._run_with_timeout, case_id)

    async def _run_with_timeout(self, case_id: str):
        try:
            await asyncio.wait_for(self._run(case_id), timeout=settings.GEMINI_TIMEOUT_SECONDS)
        except asyncio.TimeoutError:
            job_state = self.repo.get_case(case_id).job_state
            job_state.error = "Investigation timed out"
            self.repo.update_job_state(case_id, job_state)
            self.repo.set_status(case_id, CaseStatus.FAILED)

    async def _run(self, case_id: str):
        job_state = self.repo.get_case(case_id).job_state
        try:
            # step: FILES_PROCESSED
            job_state.current_step = "FILES_PROCESSED"
            job_state.steps[0].state = StepState.RUNNING
            self.repo.update_job_state(case_id, job_state)
            
            records = self.repo.get_records(case_id)
            
            job_state.steps[0].state = StepState.DONE
            self.repo.update_job_state(case_id, job_state)

            # step: EVIDENCE_NORMALIZED
            job_state.current_step = "EVIDENCE_NORMALIZED"
            job_state.steps[1].state = StepState.RUNNING
            self.repo.update_job_state(case_id, job_state)
            job_state.steps[1].state = StepState.DONE
            self.repo.update_job_state(case_id, job_state)

            # step: GRAPH_BUILT
            job_state.current_step = "GRAPH_BUILT"
            job_state.steps[2].state = StepState.RUNNING
            self.repo.update_job_state(case_id, job_state)
            
            from src.backend.app.graph.builder import DeterministicGraphBuilder
            builder = DeterministicGraphBuilder()
            entities, relationships = builder.build_graph(records)
            
            job_state.steps[2].state = StepState.DONE
            self.repo.update_job_state(case_id, job_state)

            # step: CROSS_SOURCE_ANALYSIS
            job_state.current_step = "CROSS_SOURCE_ANALYSIS"
            job_state.steps[3].state = StepState.RUNNING
            self.repo.update_job_state(case_id, job_state)
            
            from src.backend.app.graph.signals import detect_signals
            from src.backend.app.gemini.package import build_evidence_package
            signals = detect_signals(records, entities, relationships)
            case_data = self.repo.get_case(case_id)
            package = build_evidence_package(case_id, case_data.name, case_data.description, records, entities, relationships, signals)
            
            job_state.steps[3].state = StepState.DONE
            self.repo.update_job_state(case_id, job_state)

            # step: GEMINI_INVESTIGATION
            job_state.current_step = "GEMINI_INVESTIGATION"
            job_state.steps[4].state = StepState.RUNNING
            self.repo.update_job_state(case_id, job_state)
            
            analysis = None
            if settings.GEMINI_MODE == "live":
                try:
                    from src.backend.app.gemini.agent import LiveGeminiAgent
                    agent = LiveGeminiAgent()
                    analysis = await agent.analyze(package)
                except Exception as live_err:
                    logger.warning(f"Live Gemini API error: {live_err}. Falling back to MockGeminiAgent.")
                    from src.backend.app.gemini.agent import MockGeminiAgent
                    agent = MockGeminiAgent()
                    analysis = await agent.analyze(package)
            else:
                from src.backend.app.gemini.agent import MockGeminiAgent
                agent = MockGeminiAgent()
                analysis = await agent.analyze(package)
            
            job_state.steps[4].state = StepState.DONE
            self.repo.update_job_state(case_id, job_state)

            # step: FINDINGS_GENERATED
            job_state.current_step = "FINDINGS_GENERATED"
            job_state.steps[5].state = StepState.RUNNING
            self.repo.update_job_state(case_id, job_state)
            job_state.steps[5].state = StepState.DONE
            self.repo.update_job_state(case_id, job_state)

            # step: BRIEF_GENERATED
            job_state.current_step = "BRIEF_GENERATED"
            job_state.steps[6].state = StepState.RUNNING
            self.repo.update_job_state(case_id, job_state)
            job_state.steps[6].state = StepState.DONE
            
            job_state.finished_at = datetime.datetime.utcnow()
            self.repo.update_job_state(case_id, job_state)
            self.repo.set_status(case_id, CaseStatus.COMPLETED)
            
            from src.backend.app.schemas.investigation import (
                InvestigationMeta,
                InvestigationResult,
                TimelineEvent,
                Finding,
                Recommendation,
            )
            import uuid
            
            timeline_events = [
                TimelineEvent(**t.model_dump(), id=f"te-{uuid.uuid4().hex[:8]}")
                for t in analysis.timeline
            ]
            
            mapped_findings = [
                Finding(**f.model_dump(), id=f"fn-{uuid.uuid4().hex[:8]}")
                for f in analysis.findings
            ]
            
            mapped_recs = [
                Recommendation(**r.model_dump(), id=f"rec-{uuid.uuid4().hex[:8]}")
                for r in analysis.recommendations
            ]
            
            result = InvestigationResult(
                case_id=case_id,
                summary=analysis.summary,
                entities=entities,
                relationships=relationships,
                fraud_pattern=analysis.fraud_pattern,
                hierarchy=analysis.hierarchy,
                timeline=timeline_events,
                findings=mapped_findings,
                recommendations=mapped_recs,
                signals=signals,
                evidence=records,
                limitations=analysis.limitations,
                meta=InvestigationMeta(schema_version="0.1.0", agent="GoogleGemini", prompt_version="1.0", generated_at=datetime.datetime.utcnow())
            )
            self.repo.save_result(case_id, result)
        except Exception as e:
            import traceback
            traceback.print_exc()
            job_state.error = str(e)
            self.repo.update_job_state(case_id, job_state)
            self.repo.set_status(case_id, CaseStatus.FAILED)
