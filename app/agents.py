"""LangGraph orchestrator-worker workflow with two cooperating specialist agents."""
from typing import TypedDict, Any
from langgraph.graph import StateGraph, END
from .tools import search_logs, inspect_metrics, retrieve_runbook

class WorkflowState(TypedDict, total=False):
    incident: dict[str, Any]
    plan: list[str]
    diagnosis: dict[str, Any]
    resolution: dict[str, Any]

def plan_node(state: WorkflowState):
    return {"plan": ["collect logs and metrics", "diagnose incident", "retrieve runbook", "recommend next action", "apply approval policy"]}

def diagnostic_agent_node(state: WorkflowState):
    incident = state["incident"]
    log_result = search_logs(incident.get("logs", []))
    metric_result = inspect_metrics(incident.get("metrics", {}))
    signals = log_result["errors"] + metric_result["alerts"]
    if not signals:
        signals = ["No strong signal found in supplied evidence; request more telemetry."]
    return {"diagnosis": {"signals": signals, "log_tool": log_result, "metrics_tool": metric_result,
                          "summary": " | ".join(signals)}}

def resolution_agent_node(state: WorkflowState):
    incident = state["incident"]
    diagnosis = state["diagnosis"]["summary"]
    runbook = retrieve_runbook(incident.get("service", ""))
    high_risk = incident.get("severity") in ("high", "critical") or "deployment" in diagnosis.lower()
    action = "rollback_deployment" if high_risk else "inspect_dependency_and_validate"
    recommendation = ("Compare the latest deployment and dependency health; prepare a rollback plan for human review."
                      if high_risk else "Inspect flagged dependencies and validate recovery with fresh telemetry.")
    return {"resolution": {"runbook": runbook, "recommendation": recommendation,
                           "proposed_action": action, "requires_approval": high_risk}}

def build_graph():
    graph = StateGraph(WorkflowState)
    graph.add_node("planner", plan_node)
    graph.add_node("diagnostic_agent", diagnostic_agent_node)
    graph.add_node("resolution_agent", resolution_agent_node)
    graph.set_entry_point("planner")
    graph.add_edge("planner", "diagnostic_agent")
    graph.add_edge("diagnostic_agent", "resolution_agent")
    graph.add_edge("resolution_agent", END)
    return graph.compile()

_WORKFLOW = build_graph()

def orchestrate(incident: dict):
    return _WORKFLOW.invoke({"incident": incident})
