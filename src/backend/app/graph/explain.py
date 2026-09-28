from typing import Dict, List, Any
from src.backend.app.schemas.graph import Entity, Relationship
from src.backend.app.schemas.evidence import EvidenceRecord
from src.backend.app.schemas.investigation import Signal

def explain_relationship(
    rel_id: str,
    entities: List[Entity],
    relationships: List[Relationship],
    records: List[EvidenceRecord],
    signals: List[Signal]
) -> Dict[str, Any]:
    
    rel = next((r for r in relationships if r.id == rel_id), None)
    if not rel:
        return {}

    src_entity = next((e for e in entities if e.id == rel.source_entity_id), None)
    tgt_entity = next((e for e in entities if e.id == rel.target_entity_id), None)
    
    evidence = [r for r in records if r.evidence_id in rel.evidence_ids]
    
    supporting = []
    
    narrative = rel.rationale or ""
    if rel.origin == "DETERMINISTIC":
        if evidence:
            ev = evidence[0]
            narrative = f"Observed in {ev.source_file} row {ev.source_row}."
        
    return {
        "relationship": rel,
        "source_entity": src_entity,
        "target_entity": tgt_entity,
        "evidence": evidence,
        "supporting_relationships": supporting,
        "signals": signals,
        "narrative": narrative,
        "basis": "OBSERVED" if rel.origin == "DETERMINISTIC" else "INFERRED"
    }
