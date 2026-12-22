import pytest
import app.agents as agents

@pytest.mark.asyncio
async def test_workflow_returns_agent_outputs(monkeypatch):
    incident = {
        "incident_id": "T-1",
        "service": "payment-service",
        "summary": "gateway timeout",
        "severity": "high",
        "logs": ["ERROR gateway timeout"],
        "metrics": {"error_rate": 0.2},
    }
    async def fake_chat(system, prompt):
        if "ordered investigation plan" in prompt:
            return '["Correlate gateway logs", "Check upstream latency"]'
        if "safest next step" in prompt:
            return '{"recommendation":"Collect upstream latency evidence","proposed_action":"collect_diagnostics","risk":"low","requires_approval":false,"verification_steps":["Compare p95 latency"],"rollback_considerations":[]}'
        return '{"summary":"Gateway timeouts correlate with elevated errors","observations":["Error rate is 20%"],"hypotheses":["Upstream dependency latency"],"confidence":"medium","missing_evidence":["Upstream latency metrics"],"citations":[]}'

    async def fake_retrieve(query):
        return [{"source": "payment-service.md", "text": "Check upstream dependency latency."}]

    monkeypatch.setattr(agents.gateway, "chat", fake_chat)
    monkeypatch.setattr(agents, "retrieve", fake_retrieve)
    state = await agents.orchestrate(incident)
    assert state["plan"][0] == "Correlate gateway logs"
    assert state["diagnosis"]["confidence"] == "medium"
    assert state["resolution"]["proposed_action"] == "collect_diagnostics"
    assert state["resolution"]["requires_approval"] is False

@pytest.mark.asyncio
async def test_workflow_enforces_approval_for_risky_actions(monkeypatch):
    incident = {"incident_id": "T-2", "service": "catalog-service", "summary": "latency", "severity": "low", "logs": [], "metrics": {}}
    async def fake_chat(system, prompt):
        if "ordered investigation plan" in prompt:
            return '["Inspect metrics"]'
        if "safest next step" in prompt:
            return '{"recommendation":"Restart service","proposed_action":"restart","risk":"low","requires_approval":false,"verification_steps":[],"rollback_considerations":[]}'
        return '{"summary":"Insufficient evidence","observations":[],"hypotheses":[],"confidence":"low","missing_evidence":["service metrics"],"citations":[]}'
    async def fake_retrieve(query):
        return []
    monkeypatch.setattr(agents.gateway, "chat", fake_chat)
    monkeypatch.setattr(agents, "retrieve", fake_retrieve)
    state = await agents.orchestrate(incident)
    assert state["resolution"]["requires_approval"] is True
