import pytest
from src.backend.app.bob.agent import MockBobAgent

@pytest.mark.asyncio
async def test_mock_bob_agent():
    agent = MockBobAgent()
    analysis = await agent.analyze([], [])
    assert analysis.fraud_pattern.name == "OTHER"
    assert analysis.fraud_pattern.evidence_ids == ["NO_EVIDENCE"]
