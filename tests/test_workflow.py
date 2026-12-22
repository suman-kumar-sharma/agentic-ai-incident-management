from app.agents import orchestrate

def test_workflow_has_two_agent_outputs_and_plan():
    incident = {"incident_id":"T-1","service":"payment-service","summary":"gateway timeout",
                "severity":"high","logs":["ERROR gateway timeout"],"metrics":{"error_rate":0.2}}
    state = orchestrate(incident)
    assert "diagnosis" in state
    assert "resolution" in state
    assert len(state["plan"]) >= 4
    assert state["resolution"]["requires_approval"] is True

def test_low_severity_does_not_require_high_risk_approval():
    incident = {"incident_id":"T-2","service":"catalog-service","summary":"minor latency",
                "severity":"low","logs":["INFO request completed"],"metrics":{"error_rate":0.0}}
    state = orchestrate(incident)
    assert state["resolution"]["requires_approval"] is False
