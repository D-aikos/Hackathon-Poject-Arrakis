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
        if not self.api_key:
            raise ValueError("LiveBobAgent requires BOB_API_KEY.")
            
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
        full_prompt = f"{system_prompt}\n\n{user_prompt}\n\nPlease respond with ONLY raw valid JSON, no markdown formatting or extra text."
        
        import asyncio
        import os
        import tempfile
        import logging
        
        logger = logging.getLogger(__name__)
        logger.info("Invoking local bob shell...")
        
        env = os.environ.copy()
        env["BOB_API_KEY"] = self.api_key
        
        # Write prompt to a temporary file to avoid shell escaping issues with massive prompts
        with tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8') as f:
            f.write(full_prompt)
            temp_prompt_path = f.name
            
        try:
            import shutil
            bob_executable = shutil.which("bob")
            if not bob_executable:
                raise RuntimeError("bob CLI executable not found in PATH")
                
            process = await asyncio.create_subprocess_exec(
                bob_executable, "run", "-f", "json",
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=env
            )
            stdout, stderr = await process.communicate(input=full_prompt.encode('utf-8'))
            
            if process.returncode != 0:
                logger.error(f"Bob shell error: {stderr.decode('utf-8', errors='ignore')}")
                raise RuntimeError(f"Bob shell failed with exit code {process.returncode}: {stderr.decode('utf-8', errors='ignore')}")
                
            raw_output = stdout.decode('utf-8', errors='ignore').strip()
            
            try:
                cli_json = json.loads(raw_output)
                content = cli_json.get("last_message", "")
            except json.JSONDecodeError:
                content = raw_output
            
            # Clean up potential markdown formatting from the CLI output
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
                
            content = content.strip()
            print(f"DEBUG BOB OUTPUT CONTENT: {content}")
            return BobAnalysis.model_validate_json(content)
            
        finally:
            if os.path.exists(temp_prompt_path):
                os.unlink(temp_prompt_path)


