from typing import List
from src.backend.app.schemas.evidence import EvidenceRecord
from src.backend.app.schemas.graph import Entity, Relationship
from src.backend.app.schemas.investigation import Signal

def detect_signals(records: List[EvidenceRecord], entities: List[Entity], relationships: List[Relationship]) -> List[Signal]:
    signals = []
    
    # Minimal detection just for satisfying interface for now
    # Could detect SHARED_DEVICE: A device ACCESSED >= 2 distinct accounts
    device_account_map = {}
    for r in relationships:
        if r.relationship_type == "ACCESSED":
            if r.source_entity_id not in device_account_map:
                device_account_map[r.source_entity_id] = set()
            device_account_map[r.source_entity_id].add(r.target_entity_id)
            
    for dev_id, accs in device_account_map.items():
        if len(accs) >= 2:
            signals.append(Signal(
                id=f"SIG-SHARED-DEV-{dev_id.split(':')[-1]}",
                signal_type="SHARED_DEVICE",
                description=f"Device {dev_id} accessed {len(accs)} distinct accounts.",
                entity_ids=[dev_id] + list(accs),
                evidence_ids=["NO_EVIDENCE_MAPPED_YET"], # In real impl, grab from relationships
                metrics={"account_count": len(accs)}
            ))
            
    return signals
