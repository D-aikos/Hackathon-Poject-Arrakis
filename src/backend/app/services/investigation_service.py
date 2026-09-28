import uuid
import datetime
from fastapi import BackgroundTasks
from src.backend.app.storage.database import db
from src.backend.app.schemas.case import Case
from src.backend.app.schemas.common import CaseStatus
from src.backend.app.schemas.evidence import EvidenceRecord
from src.backend.app.schemas.investigation import InvestigationResult, InvestigationMeta, TimelineEvent, Finding, Recommendation
from src.backend.app.services.ports import IngestionPort, GraphBuilderPort, BobAgentPort
from src.backend.app.services.stubs import StubIngestion, StubGraphBuilder, StubBobAgent

class InvestigationService:
    def __init__(self, ingestion: IngestionPort = None, graph_builder: GraphBuilderPort = None, bob_agent: BobAgentPort = None):
        self.ingestion = ingestion or StubIngestion()
        self.graph_builder = graph_builder or StubGraphBuilder()
        self.bob_agent = bob_agent or StubBobAgent()

    def create_case(self, name: str, description: str = None) -> Case:
        case_id = str(uuid.uuid4())
        case = Case(
            case_id=case_id,
            name=name,
            description=description,
            status=CaseStatus.CREATED,
            created_at=datetime.datetime.now()
        )
        db.cases[case_id] = case
        db.evidence[case_id] = []
        return case

    def add_evidence(self, case_id: str, content: bytes, filename: str):
        if case_id not in db.cases:
            raise ValueError("Case not found")
        records = self.ingestion.parse_file(content, filename)
        db.evidence[case_id].extend(records)
        db.cases[case_id].status = CaseStatus.EVIDENCE_UPLOADED

    async def _run_investigation(self, case_id: str):
        try:
            case = db.cases[case_id]
            case.status = CaseStatus.PROCESSING
            
            evidence = db.evidence[case_id]
            entities, relationships = self.graph_builder.build_graph(evidence)
            
            bob_analysis = await self.bob_agent.analyze(entities, relationships)
            
            result = InvestigationResult(
                case_id=case_id,
                summary=bob_analysis.summary,
                entities=entities,
                relationships=relationships,
                fraud_pattern=bob_analysis.fraud_pattern,
                hierarchy=bob_analysis.hierarchy,
                timeline=[
                    TimelineEvent(
                        id=f"evt_{i}",
                        timestamp=e.timestamp,
                        event_type=e.event_type,
                        description=e.description,
                        entity_ids=e.entity_ids,
                        evidence_ids=e.evidence_ids
                    ) for i, e in enumerate(bob_analysis.timeline)
                ],
                findings=[
                    Finding(
                        id=f"fnd_{i}",
                        title=f.title,
                        description=f.description,
                        basis=f.basis,
                        confidence=f.confidence,
                        severity=f.severity,
                        entity_ids=f.entity_ids,
                        evidence_ids=f.evidence_ids,
                        uncertainty_note=f.uncertainty_note
                    ) for i, f in enumerate(bob_analysis.findings)
                ],
                recommendations=[
                    Recommendation(
                        id=f"rec_{i}",
                        action=r.action,
                        rationale=r.rationale,
                        evidence_ids=r.evidence_ids,
                        priority=r.priority
                    ) for i, r in enumerate(bob_analysis.recommendations)
                ],
                signals=[],
                limitations=bob_analysis.limitations,
                meta=InvestigationMeta(
                    schema_version="0.1.0",
                    agent="Bob Stub",
                    prompt_version="1.0",
                    generated_at=datetime.datetime.now()
                )
            )
            
            db.results[case_id] = result
            case.status = CaseStatus.COMPLETED
        except Exception as e:
            db.cases[case_id].status = CaseStatus.FAILED
            print(f"Investigation failed: {e}")

    def start_investigation(self, case_id: str, background_tasks: BackgroundTasks):
        if case_id not in db.cases:
            raise ValueError("Case not found")
        background_tasks.add_task(self._run_investigation, case_id)
