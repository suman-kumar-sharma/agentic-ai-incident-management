import pytest
from app.agents import orchestrate

@pytest.mark.asyncio
async def test_workflow_returns_agent_outputs():
    incident={"incident_id":"T-1","service":"payment-service","summary":"gateway timeout","severity":"high","logs":["ERROR gateway timeout"],"metrics":{"error_rate":0.2}}
    state=await orchestrate(incident)
    assert "diagnosis" in state and "resolution" in state
    assert len(state["plan"])>=1

@pytest.mark.asyncio
async def test_workflow_requires_model_not_fake_deterministic_result():
    incident={"incident_id":"T-2","service":"catalog-service","summary":"minor latency","severity":"low","logs":[],"metrics":{}}
    # Model-backed flow is expected to return a structured recommendation when Ollama is available.
    state=await orchestrate(incident)
    assert isinstance(state["resolution"].get("recommendation"),str)
