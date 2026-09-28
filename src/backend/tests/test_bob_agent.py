import pytest
from src.backend.app.bob.agent import MockBobAgent

@pytest.mark.asyncio
async def test_mock_bob_agent():
    agent = MockBobAgent()
    from src.backend.app.schemas.package import EvidencePackage
    package = EvidencePackage(case_id="1", case_name="t", case_description="t", files=[], signals=[], entities=[], direct_relationships=[], evidence=[])
    analysis = await agent.analyze(package)
    assert analysis.fraud_pattern.name == "OTHER"
    assert analysis.fraud_pattern.evidence_ids == ["NO_EVIDENCE"]
