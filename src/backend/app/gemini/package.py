from typing import List, Dict
from src.backend.app.schemas.evidence import EvidenceRecord
from src.backend.app.schemas.graph import Entity, Relationship
from src.backend.app.schemas.investigation import Signal
from src.backend.app.schemas.package import EvidencePackage, FileSummary, CompactEvidence
from src.backend.app.schemas.common import DetectedType

def build_evidence_package(
    case_id: str,
    case_name: str,
    case_description: str | None,
    records: List[EvidenceRecord],
    entities: List[Entity],
    relationships: List[Relationship],
    signals: List[Signal],
    max_records: int = 800
) -> EvidencePackage:
    
    file_summaries: Dict[str, FileSummary] = {}
    for r in records:
        if r.source_file not in file_summaries:
            file_summaries[r.source_file] = FileSummary(
                filename=r.source_file,
                detected_type=getattr(DetectedType, r.type.value, DetectedType.UNKNOWN),
                record_count=0
            )
        file_summaries[r.source_file].record_count += 1
        
    compact_evidence = []
    dropped = max(0, len(records) - max_records)
    for r in records[:max_records]:
        compact_evidence.append(
            CompactEvidence(
                id=r.evidence_id,
                type=r.type,
                ts=r.timestamp,
                src=f"{r.source_file}#{r.source_row}",
                attrs=r.attributes
            )
        )

    compact_entities = []
    for e in entities:
        compact_entities.append(Entity(
            id=e.id,
            type=e.type,
            value=e.value,
            display_name=e.display_name,
            attributes=e.attributes,
            evidence_ids=[]
        ))

    return EvidencePackage(
        case_id=case_id,
        case_name=case_name,
        case_description=case_description,
        files=list(file_summaries.values()),
        entities=compact_entities,
        direct_relationships=relationships,
        signals=signals,
        evidence=compact_evidence,
        stats={
            "total_records": len(records),
            "dropped_for_budget": dropped,
        }
    )
