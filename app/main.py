from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .models import IncidentRequest, ApprovalRequest
from .agents import orchestrate
from .memory import save_incident, get_incident, audit
from .tracing import trace_event

app = FastAPI(title="Agentic AI Incident Management", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173","http://127.0.0.1:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
PENDING: dict[str, str] = {}

@app.get("/health")
def health():
    return {"status": "ok", "mode": "local-demo"}

@app.post("/incidents/analyze")
def analyze(request: IncidentRequest):
    try:
        state = orchestrate(request.model_dump())
        diagnosis = state["diagnosis"]["summary"]
        resolution = state["resolution"]
        save_incident(request.incident_id, request.service, request.summary, diagnosis, resolution["recommendation"])
        audit(request.incident_id, "analysis_completed", "system", diagnosis)
        if resolution["requires_approval"]:
            PENDING[request.incident_id] = resolution["proposed_action"]
        trace_event({"incident_id": request.incident_id, "event": "analysis_completed", "plan": state["plan"], "timestamp": datetime.now(timezone.utc).isoformat()})
        return {"incident_id": request.incident_id, "plan": state["plan"], "diagnostic_agent": state["diagnosis"], "resolution_agent": resolution, "approval_status": "pending" if resolution["requires_approval"] else "not_required"}
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception as exc:
        trace_event({"incident_id": request.incident_id, "event": "workflow_error", "error": type(exc).__name__})
        raise HTTPException(status_code=500, detail="Workflow failed safely; inspect local trace.")

@app.post("/approvals/{incident_id}")
def approve(incident_id: str, request: ApprovalRequest):
    if incident_id not in PENDING:
        raise HTTPException(status_code=404, detail="No pending high-risk action for this incident")
    action = PENDING.pop(incident_id)
    status = "approved_mock_execution" if request.approved else "rejected"
    audit(incident_id, status, request.reviewer, f"{action}: {request.comment}")
    trace_event({"incident_id": incident_id, "event": status, "reviewer": request.reviewer})
    return {"incident_id": incident_id, "action": action, "status": status, "note": "Simulation only: no infrastructure action was executed."}

@app.get("/memory/{incident_id}")
def memory(incident_id: str):
    item = get_incident(incident_id)
    if not item:
        raise HTTPException(status_code=404, detail="Incident not found")
    return item
