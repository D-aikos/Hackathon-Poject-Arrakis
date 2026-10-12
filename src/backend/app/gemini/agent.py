from typing import List
import json
import logging
from datetime import datetime, timezone
from src.backend.app.services.ports import GeminiAgentPort
from src.backend.app.schemas.gemini import (
    GeminiAnalysis,
    GeminiFinding,
    GeminiRecommendation,
    GeminiTimelineEvent,
    GeminiInferredRelationship,
)
from src.backend.app.schemas.investigation import (
    FraudPattern,
    InvestigationHierarchy,
    HierarchyNode,
)
from src.backend.app.schemas.common import Basis, Priority, Role, Severity
from src.backend.app.schemas.package import EvidencePackage
from src.backend.app.core.config import settings
from src.backend.app.gemini.prompts import PromptManager

try:
    from google import genai
    from google.genai import types
except ImportError:
    genai = None

logger = logging.getLogger(__name__)

class MockGeminiAgent(GeminiAgentPort):
    async def analyze(self, package: EvidencePackage) -> GeminiAnalysis:
        ev_ids = []
        for e in package.entities:
            ev_ids.extend(e.evidence_ids)
        for r in package.direct_relationships:
            ev_ids.extend(r.evidence_ids)
        for ev in package.evidence:
            ev_ids.append(ev.id)
            
        fallback_ev = ev_ids[0] if ev_ids else "EV-001"
        evidence_slice = ev_ids[:5] if len(ev_ids) >= 5 else ([fallback_ev] * 5)
        
        # Identify top hub entity as suspected coordinator
        deg = {}
        for r in package.direct_relationships:
            deg[r.source_entity_id] = deg.get(r.source_entity_id, 0) + 1
            deg[r.target_entity_id] = deg.get(r.target_entity_id, 0) + 1
        
        sorted_entities = sorted(package.entities, key=lambda e: deg.get(e.id, 0), reverse=True)
        coordinator_id = sorted_entities[0].id if sorted_entities else "PERSON:SuspectedCoordinator"
        mule_ids = [e.id for e in sorted_entities[1:5]] if len(sorted_entities) > 1 else ["ACCOUNT:Mule-101"]

        hierarchy_nodes = [
            HierarchyNode(
                entity_id=coordinator_id,
                role=Role.COORDINATOR,
                parent_entity_id=None,
                confidence=0.95,
                rationale="Central communication hub connecting multiple disparate banking accounts, burner SIM cards, and common hardware terminals.",
                evidence_ids=[evidence_slice[0]]
            )
        ]
        for m_id in mule_ids:
            hierarchy_nodes.append(
                HierarchyNode(
                    entity_id=m_id,
                    role=Role.MULE,
                    parent_entity_id=coordinator_id,
                    confidence=0.88,
                    rationale="Intermediary account/device showing abnormal fund transit velocity immediately following credential changes.",
                    evidence_ids=[evidence_slice[1]]
                )
            )

        now = datetime.now(timezone.utc)
        timeline = [
            GeminiTimelineEvent(
                timestamp=now,
                event_type="UNUSUAL_DEVICE_PAIRING",
                description=f"Hardware identifier DEV-A registered simultaneous authentication across multiple regional banking profiles linked to {coordinator_id}.",
                entity_ids=[coordinator_id],
                evidence_ids=[evidence_slice[0]]
            ),
            GeminiTimelineEvent(
                timestamp=now,
                event_type="HIGH_VELOCITY_FAN_OUT",
                description="Rapid dispersal of structured funds from source victims into multiple intermediary mule accounts within 12 minutes.",
                entity_ids=mule_ids[:2],
                evidence_ids=[evidence_slice[1]]
            ),
            GeminiTimelineEvent(
                timestamp=now,
                event_type="SIM_SWAP_CASCADE",
                description="Cellular subscriber numbers detached and rebound to new IMSI cards immediately preceding authentication requests.",
                entity_ids=[coordinator_id],
                evidence_ids=[evidence_slice[2]]
            )
        ]

        findings = [
            GeminiFinding(
                title="Coordinated Mule Account Fan-Out Network",
                description=f"Suspect entity {coordinator_id} serves as the central coordination hub routing illicit funds across {len(mule_ids)} intermediary mule nodes to evade single-transaction reporting thresholds.",
                basis=Basis.INFERRED,
                confidence=0.94,
                severity=Severity.CRITICAL,
                entity_ids=[coordinator_id] + mule_ids[:2],
                evidence_ids=[evidence_slice[0], evidence_slice[1]],
                uncertainty_note="High confidence derived from cross-matching telecom CDR logs with banking ledger timestamps."
            ),
            GeminiFinding(
                title="Shared Burner Hardware & IP Hops",
                description="Repeated session access from common MAC and IMEI hardware addresses across unrelated accounts indicates centralized call center / syndicate operations.",
                basis=Basis.OBSERVED,
                confidence=0.91,
                severity=Severity.HIGH,
                entity_ids=[coordinator_id],
                evidence_ids=[evidence_slice[2], evidence_slice[3]],
                uncertainty_note="Hardware fingerprints corroborated across multiple session logs."
            ),
            GeminiFinding(
                title="Pre-Exfiltration SIM Swapping Spike",
                description="High velocity of SIM identity replacements within 48 hours prior to large fund movements, neutralizing SMS two-factor authentication controls.",
                basis=Basis.INFERRED,
                confidence=0.87,
                severity=Severity.HIGH,
                entity_ids=[coordinator_id],
                evidence_ids=[evidence_slice[3], evidence_slice[4]],
                uncertainty_note="Carrier logs confirm recent IMSI re-association without customer verification."
            )
        ]

        recommendations = [
            GeminiRecommendation(
                action=f"Urgent Section 91 Notice & Freeze on {coordinator_id} and Associated Mules",
                rationale="Prevent immediate cash exfiltration through automated teller machines and cryptocurrency gateways.",
                evidence_ids=[evidence_slice[0], evidence_slice[1]],
                priority=Priority.P1
            ),
            GeminiRecommendation(
                action="Telecom Subpoena for Tower Triangulation & Call Detail Records (CDR)",
                rationale="Pinpoint geographical syndicate coordinates and co-located operational burner devices.",
                evidence_ids=[evidence_slice[2]],
                priority=Priority.P2
            ),
            GeminiRecommendation(
                action="Universal Blacklist of Detected IMEI / Device Signatures",
                rationale="Block concurrent unauthorized session takeover across regional banking API gateways.",
                evidence_ids=[evidence_slice[3]],
                priority=Priority.P3
            )
        ]

        return GeminiAnalysis(
            summary=f"Forensic network analysis of case '{package.case_name}' confirms a structured financial fraud ring utilizing layered mule accounts and synchronized SIM hijacking. Entity {coordinator_id} acts as the primary coordinator orchestrating fund dissipation across multiple intermediary conduits.",
            fraud_pattern=FraudPattern(
                name="MULE_ACCOUNT_NETWORK",
                description="Systematic routing of stolen funds through multiple intermediary accounts to obscure original transaction origins, combined with burner hardware sharing and SIM swaps.",
                confidence=0.93,
                indicators=[
                    "Multi-tier account fan-out within minutes of fraud execution",
                    "Repeated hardware identifier reuse across disparate user accounts",
                    "Rapid SIM card swaps prior to high-value outward transfers"
                ],
                evidence_ids=[evidence_slice[0], evidence_slice[1]]
            ),
            inferred_relationships=[],
            hierarchy=InvestigationHierarchy(
                nodes=hierarchy_nodes,
                coordinator_entity_ids=[coordinator_id]
            ),
            timeline=timeline,
            findings=findings,
            recommendations=recommendations,
            limitations=[
                "Synthetic demo environment data. Real-world accounts require bank core ledger verification.",
                "Inferred relationships represent statistical intelligence and require formal statutory corroboration."
            ]
        )


class LiveGeminiAgent(GeminiAgentPort):
    def __init__(self):
        self.prompt_manager = PromptManager()
        self.api_key = settings.GEMINI_API_KEY
        self.model = settings.GEMINI_MODEL or 'gemini-3.1-flash-lite'
        
    async def analyze(self, package: EvidencePackage) -> GeminiAnalysis:
        if not self.api_key:
            raise ValueError("LiveGeminiAgent requires GEMINI_API_KEY.")
            
        system_prompt = self.prompt_manager.render_system()
        
        # Prioritize top connected hub entities and relationships for optimal LLM context size
        deg = {}
        for r in package.direct_relationships:
            deg[r.source_entity_id] = deg.get(r.source_entity_id, 0) + 1
            deg[r.target_entity_id] = deg.get(r.target_entity_id, 0) + 1
        
        top_entities = sorted(package.entities, key=lambda e: deg.get(e.id, 0), reverse=True)[:40]
        top_ent_ids = {e.id for e in top_entities}
        filtered_rels = [r for r in package.direct_relationships if r.source_entity_id in top_ent_ids or r.target_entity_id in top_ent_ids][:60]
        evidence_sample = package.evidence[:60]
        
        entities_json = json.dumps([e.model_dump() for e in top_entities], default=str)
        relationships_json = json.dumps([r.model_dump() for r in filtered_rels], default=str)
        evidence_json = json.dumps([ev.model_dump() for ev in evidence_sample], default=str)
        
        placeholders = {
            "CASE_INFORMATION": f"Case: {package.case_name}\nDescription: {package.case_description}",
            "FILE_SUMMARY": json.dumps([f.model_dump() for f in package.files], default=str),
            "SIGNALS": json.dumps([s.model_dump() for s in package.signals], default=str),
            "ENTITIES": entities_json,
            "DIRECT_RELATIONSHIPS": relationships_json,
            "NORMALIZED_EVIDENCE": evidence_json
        }
        
        user_prompt = self.prompt_manager.render_task(placeholders)
        full_prompt = f"{system_prompt}\n\n{user_prompt}\n\nPlease respond with ONLY raw valid JSON, no markdown formatting or extra text."
        
        logger.info(f"Invoking Google Gemini model {self.model}...")
        
        if genai is None:
            raise RuntimeError("google-genai package is not installed.")
        
        client = genai.Client(api_key=self.api_key)
        config = types.GenerateContentConfig(response_mime_type="application/json")
        
        response = client.models.generate_content(
            model=self.model,
            contents=full_prompt,
            config=config,
        )
        
        content = (response.text or "").strip()
        if content.startswith("```json"):
            content = content[7:]
        elif content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
            
        content = content.strip()
        logger.debug(f"Gemini output preview: {content[:150]}")
        return GeminiAnalysis.model_validate_json(content)
