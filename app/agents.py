"""Model-powered LangGraph workflow. Each reasoning node calls the configured LLM."""
import json
from typing import TypedDict, Any
from langgraph.graph import StateGraph, END
from app.llm.ollama import gateway
from app.rag.ingest import retrieve
from app.tools import search_logs, inspect_metrics

class WorkflowState(TypedDict, total=False):
    incident: dict[str, Any]
    plan: list[str]
    evidence: dict[str, Any]
    retrieved_context: list[dict]
    diagnosis: dict[str, Any]
    resolution: dict[str, Any]

async def planner_node(state: WorkflowState):
    incident = state["incident"]
    prompt = f"Create a concise ordered investigation plan for this incident. Return JSON array of strings only. Incident: {json.dumps(incident)}"
    raw = await gateway.chat("You are a senior SRE incident commander. Plan only read-only investigation steps. Never authorize remediation.", prompt)
    try:
        plan = json.loads(raw)
        if not isinstance(plan, list) or not all(isinstance(x, str) for x in plan):
            raise ValueError()
    except (ValueError, TypeError):
        plan = ["Validate incident evidence", "Correlate logs and metrics", "Retrieve relevant runbooks", "Assess likely causes and safe next steps"]
    return {"plan": plan[:8]}

async def diagnostic_agent_node(state: WorkflowState):
    incident = state["incident"]
    evidence = {"logs": search_logs(incident.get("logs", [])),
                "metrics": inspect_metrics(incident.get("metrics", {}))}
    query = f"Service: {incident.get('service')}. Incident: {incident.get('summary')}. Evidence: {json.dumps(evidence)}"
    context = await retrieve(query)
    prompt = f"""Analyze this incident using only the supplied evidence and retrieved runbook passages.
Separate observed facts from hypotheses. Cite source filenames and page numbers. State uncertainty and missing evidence.
Incident: {json.dumps(incident)}
Tool evidence: {json.dumps(evidence)}
Retrieved passages: {json.dumps(context)}
Return valid JSON with keys summary, observations (array), hypotheses (array), confidence (low/medium/high), missing_evidence (array), citations (array)."""
    raw = await gateway.chat("You are a principal site reliability engineer. Do not invent evidence or claim certainty without support.", prompt)
    try:
        diagnosis = json.loads(raw)
    except ValueError:
        diagnosis = {"summary": raw, "observations": [], "hypotheses": [], "confidence": "low",
                     "missing_evidence": ["Model response was not valid JSON; review raw analysis."], "citations": []}
    return {"evidence": evidence, "retrieved_context": context, "diagnosis": diagnosis}

async def resolution_agent_node(state: WorkflowState):
    incident = state["incident"]
    prompt = f"""Based on the incident, diagnosis and runbook evidence, propose the safest next step.
Do not execute anything. Any restart, rollback, write, data mutation or customer-impacting action requires human approval.
Incident: {json.dumps(incident)}
Diagnosis: {json.dumps(state['diagnosis'])}
Retrieved evidence: {json.dumps(state.get('retrieved_context', []))}
Return valid JSON: recommendation, proposed_action, risk (low/medium/high), requires_approval (boolean), verification_steps (array), rollback_considerations (array)."""
    raw = await gateway.chat("You are a cautious incident response lead. Recommend, never execute remediation.", prompt)
    try:
        result = json.loads(raw)
        if not isinstance(result, dict):
            raise ValueError()
    except (ValueError, TypeError):
        result = {"recommendation": raw, "proposed_action": "manual_review", "risk": "high",
                  "requires_approval": True, "verification_steps": [], "rollback_considerations": []}
    if result.get("risk") in ("medium", "high") or result.get("proposed_action") not in ("observe", "collect_diagnostics"):
        result["requires_approval"] = True
    return {"resolution": result}

def build_graph():
    graph = StateGraph(WorkflowState)
    graph.add_node("planner", planner_node)
    graph.add_node("diagnostic_agent", diagnostic_agent_node)
    graph.add_node("resolution_agent", resolution_agent_node)
    graph.set_entry_point("planner")
    graph.add_edge("planner", "diagnostic_agent")
    graph.add_edge("diagnostic_agent", "resolution_agent")
    graph.add_edge("resolution_agent", END)
    return graph.compile()

workflow = build_graph()

async def orchestrate(incident: dict):
    return await workflow.ainvoke({"incident": incident})
