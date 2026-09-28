from typing import List
from src.backend.app.services.ports import BobAgentPort
from src.backend.app.schemas.bob import BobAnalysis
from src.backend.app.schemas.investigation import FraudPattern, InvestigationHierarchy
from src.backend.app.schemas.graph import Entity, Relationship

from src.backend.app.schemas.package import EvidencePackage

class MockBobAgent(BobAgentPort):
    async def analyze(self, package: EvidencePackage) -> BobAnalysis:
        ev_ids = []
        for e in package.entities:
            ev_ids.extend(e.evidence_ids)
        for r in package.direct_relationships:
            ev_ids.extend(r.evidence_ids)
        
        fallback_ev = ev_ids[0] if ev_ids else "NO_EVIDENCE"

        return BobAnalysis(
            summary="Mock analysis returned by fallback agent.",
            fraud_pattern=FraudPattern(
                name="OTHER",
                description="Mock fallback description.",
                confidence=0.5,
                indicators=[],
                evidence_ids=[fallback_ev]
            ),
            inferred_relationships=[],
            hierarchy=InvestigationHierarchy(nodes=[], coordinator_entity_ids=[]),
            timeline=[],
            findings=[],
            recommendations=[],
            limitations=["Mock agent in use."]
        )

import json
import httpx
from src.backend.app.core.config import settings
from src.backend.app.bob.prompts import PromptManager

class LiveBobAgent(BobAgentPort):
    def __init__(self):
        self.prompt_manager = PromptManager()
        self.api_url = settings.BOB_API_URL
        self.api_key = settings.BOB_API_KEY
        self.model = settings.BOB_MODEL
        
    async def analyze(self, package: EvidencePackage) -> BobAnalysis:
        if not self.api_key or not self.api_url:
            raise ValueError("LiveBobAgent requires BOB_API_KEY and BOB_API_URL.")
            
        system_prompt = self.prompt_manager.render_system()
        
        entities_json = json.dumps([e.model_dump() for e in package.entities], default=str)
        relationships_json = json.dumps([r.model_dump() for r in package.direct_relationships], default=str)
        evidence_json = json.dumps([ev.model_dump() for ev in package.evidence], default=str)
        
        placeholders = {
            "CASE_INFORMATION": f"Case: {package.case_name}\nDescription: {package.case_description}",
            "FILE_SUMMARY": json.dumps([f.model_dump() for f in package.files], default=str),
            "SIGNALS": json.dumps([s.model_dump() for s in package.signals], default=str),
            "ENTITIES": entities_json,
            "DIRECT_RELATIONSHIPS": relationships_json,
            "NORMALIZED_EVIDENCE": evidence_json
        }
        
        user_prompt = self.prompt_manager.render_task(placeholders)
        
        async with httpx.AsyncClient(timeout=settings.BOB_TIMEOUT_SECONDS) as client:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                "response_format": {"type": "json_object"}
            }
            
            response = await client.post(self.api_url, json=payload, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            
            return BobAnalysis.model_validate_json(content)

