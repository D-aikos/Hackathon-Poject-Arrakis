import hashlib
from typing import List, Tuple

from src.backend.app.services.ports import GraphBuilderPort
from src.backend.app.schemas.evidence import EvidenceRecord, EvidenceType
from src.backend.app.schemas.graph import Entity, Relationship
from src.backend.app.schemas.common import EntityType, RelationshipType, Confidence, Origin

class DeterministicGraphBuilder(GraphBuilderPort):
    def build_graph(self, evidence: List[EvidenceRecord]) -> Tuple[List[Entity], List[Relationship]]:
        entities = {}
        relationships = {}
        
        def add_entity(e_type: EntityType, value: str, ev_id: str, attrs: dict = None):
            if not value: return None
            e_id = f"{e_type.value}:{value}"
            if e_id not in entities:
                entities[e_id] = Entity(id=e_id, type=e_type, value=value, attributes=attrs or {}, evidence_ids=[])
            if ev_id not in entities[e_id].evidence_ids:
                entities[e_id].evidence_ids.append(ev_id)
            return e_id

        def add_relationship(src_id: str, tgt_id: str, rel_type: RelationshipType, ev_id: str):
            if not src_id or not tgt_id: return
            hash_str = f"{src_id}|{tgt_id}|{rel_type.value}"
            rel_id = "REL-" + hashlib.sha1(hash_str.encode('utf-8')).hexdigest()[:10]
            if rel_id not in relationships:
                relationships[rel_id] = Relationship(
                    id=rel_id,
                    source_entity_id=src_id,
                    target_entity_id=tgt_id,
                    relationship_type=rel_type,
                    confidence=1.0,
                    evidence_ids=[ev_id] if ev_id else ["NO_EVIDENCE"],
                    origin=Origin.DETERMINISTIC
                )
            elif ev_id and ev_id not in relationships[rel_id].evidence_ids:
                relationships[rel_id].evidence_ids.append(ev_id)
        
        for rec in evidence:
            attrs = rec.attributes
            ev_id = rec.evidence_id
            
            if rec.type == EvidenceType.TRANSACTION:
                src = add_entity(EntityType.ACCOUNT, attrs.get("sender_account"), ev_id)
                tgt = add_entity(EntityType.ACCOUNT, attrs.get("receiver_account"), ev_id)
                upi = add_entity(EntityType.UPI_ID, attrs.get("upi_id"), ev_id)
                add_relationship(src, tgt, RelationshipType.TRANSFERRED_TO, ev_id)
                add_relationship(tgt, upi, RelationshipType.HAS_UPI, ev_id)
                
            elif rec.type == EvidenceType.CALL:
                src = add_entity(EntityType.PHONE, attrs.get("caller_number") or attrs.get("caller_phone"), ev_id)
                tgt = add_entity(EntityType.PHONE, attrs.get("receiver_number") or attrs.get("receiver_phone"), ev_id)
                tower = add_entity(EntityType.CELL_TOWER, attrs.get("cell_tower_id") or attrs.get("tower_id"), ev_id)
                add_relationship(src, tgt, RelationshipType.CALLED, ev_id)
                add_relationship(src, tower, RelationshipType.OBSERVED_AT, ev_id)

            elif rec.type == EvidenceType.SIM:
                sim = add_entity(EntityType.SIM, attrs.get("sim_id") or attrs.get("imsi"), ev_id)
                phone = add_entity(EntityType.PHONE, attrs.get("phone_number"), ev_id)
                person = add_entity(EntityType.PERSON, attrs.get("customer_id") or attrs.get("subscriber_id"), ev_id)
                add_relationship(sim, phone, RelationshipType.HAS_NUMBER, ev_id)
                add_relationship(sim, person, RelationshipType.REGISTERED_TO, ev_id)

            elif rec.type == EvidenceType.DEVICE:
                dev = add_entity(EntityType.DEVICE, attrs.get("device_id") or attrs.get("imei"), ev_id)
                acc = add_entity(EntityType.ACCOUNT, attrs.get("account_id"), ev_id)
                ip = add_entity(EntityType.IP, attrs.get("ip_address"), ev_id)
                add_relationship(dev, acc, RelationshipType.ACCESSED, ev_id)
                add_relationship(dev, ip, RelationshipType.USED_IP, ev_id)

            elif rec.type == EvidenceType.PERSON:
                person = add_entity(EntityType.PERSON, attrs.get("person_id"), ev_id)
                phone = add_entity(EntityType.PHONE, attrs.get("phone_number"), ev_id)
                acc = add_entity(EntityType.ACCOUNT, attrs.get("account_id") or attrs.get("primary_account"), ev_id)
                add_relationship(phone, person, RelationshipType.ASSOCIATED_WITH, ev_id)
                add_relationship(person, acc, RelationshipType.OWNS, ev_id)

            elif rec.type == EvidenceType.IP:
                ip = add_entity(EntityType.IP, attrs.get("ip_address"), ev_id)
                dev = add_entity(EntityType.DEVICE, attrs.get("device_id"), ev_id)
                add_relationship(dev, ip, RelationshipType.USED_IP, ev_id)

            elif rec.type == EvidenceType.LOCATION:
                loc = add_entity(EntityType.LOCATION, attrs.get("location_id") or attrs.get("coordinates"), ev_id)
                dev = add_entity(EntityType.DEVICE, attrs.get("device_id"), ev_id)
                phone = add_entity(EntityType.PHONE, attrs.get("phone_number"), ev_id)
                add_relationship(dev, loc, RelationshipType.OBSERVED_AT, ev_id)
                add_relationship(phone, loc, RelationshipType.OBSERVED_AT, ev_id)

        return list(entities.values()), list(relationships.values())
