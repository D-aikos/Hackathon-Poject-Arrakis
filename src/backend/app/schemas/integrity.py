from typing import List

from .evidence import EvidenceRecord
from .investigation import InvestigationResult


def validate_referential_integrity(result: InvestigationResult, records: List[EvidenceRecord]):
    evidence_ids = {r.evidence_id for r in records}
    entity_ids = {e.id for e in result.entities}

    for rel in result.relationships:
        for eid in rel.evidence_ids:
            if eid not in evidence_ids:
                raise ValueError(f"Relationship {rel.id} references unknown evidence {eid}")
        if rel.source_entity_id not in entity_ids or rel.target_entity_id not in entity_ids:
            raise ValueError(f"Relationship {rel.id} references unknown entity")

    for f in result.findings:
        for eid in f.evidence_ids:
            if eid not in evidence_ids:
                raise ValueError(f"Finding {f.id} references unknown evidence {eid}")
        for ent_id in f.entity_ids:
            if ent_id not in entity_ids:
                raise ValueError(f"Finding {f.id} references unknown entity {ent_id}")

    parents = {}
    for node in result.hierarchy.nodes:
        parents[node.entity_id] = node.parent_entity_id
    
    for node in result.hierarchy.nodes:
        current = node.entity_id
        visited = set()
        while current:
            if current in visited:
                raise ValueError(f"Cycle detected in hierarchy at {current}")
            visited.add(current)
            current = parents.get(current)
