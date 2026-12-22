from datetime import datetime, timezone
from pathlib import Path
import tempfile
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from app.config import settings
from .models import IncidentRequest, ApprovalRequest
from .agents import orchestrate
from .memory import save_incident, get_incident, audit, create_pending_approval, decide_approval, engine
from .tracing import trace_event
from .rag.ingest import ingest_file, retrieve

app = FastAPI(title=settings.app_name, version="2.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/health")
async def health():
    components = {"postgresql": "ok", "qdrant": "unknown", "ollama": "unknown"}
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception:
        components["postgresql"] = "unavailable"
    try:
        from app.rag.store import store
        components["qdrant"] = "ok" if store.client.get_collections() is not None else "unavailable"
    except Exception:
        components["qdrant"] = "unavailable"
    try:
        import httpx
        async with httpx.AsyncClient(timeout=3) as client:
            response = await client.get(f"{settings.ollama_base_url}/api/tags")
            response.raise_for_status()
            components["ollama"] = "ok"
    except Exception:
        components["ollama"] = "unavailable"
    healthy = all(value == "ok" for value in components.values())
    return {"status": "ok" if healthy else "degraded", "mode": "model-powered", "model": settings.ollama_chat_model, "components": components}

@app.post("/incidents/analyze")
async def analyze(request: IncidentRequest):
    try:
        state = await orchestrate(request.model_dump())
        diagnosis = state["diagnosis"].get("summary", "")
        resolution = state["resolution"]
        save_incident(request.incident_id, request.service, request.summary, diagnosis, resolution.get("recommendation", ""))
        audit(request.incident_id, "analysis_completed", "system", diagnosis)
        if resolution.get("requires_approval"):
            create_pending_approval(request.incident_id, resolution.get("proposed_action", "manual_review"))
        trace_event({"incident_id": request.incident_id, "event": "analysis_completed", "plan": state["plan"],
                     "retrieved_chunks": len(state.get("retrieved_context", [])), "timestamp": datetime.now(timezone.utc).isoformat()})
        return {"incident_id": request.incident_id, "plan": state["plan"], "diagnostic_agent": state["diagnosis"],
                "retrieved_context": state.get("retrieved_context", []), "resolution_agent": resolution,
                "approval_status": "pending" if resolution.get("requires_approval") else "not_required"}
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception as exc:
        trace_event({"incident_id": request.incident_id, "event": "workflow_error", "error": type(exc).__name__})
        raise HTTPException(status_code=503, detail="Model, retrieval or persistence service unavailable. Check dependency health.")

@app.post("/knowledge/ingest")
async def knowledge_ingest(file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".pdf", ".md", ".txt"}:
        raise HTTPException(status_code=415, detail="Only PDF, Markdown and TXT files are supported")
    content = await file.read()
    if len(content) > 15 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File exceeds 15 MB limit")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / ("upload" + suffix)
        path.write_bytes(content)
        try:
            result = await ingest_file(path)
            result["source"] = file.filename
            return result
        except Exception as exc:
            raise HTTPException(status_code=503, detail=f"Ingestion failed: {type(exc).__name__}")

@app.post("/knowledge/search")
async def knowledge_search(payload: dict):
    query = payload.get("query")
    if not isinstance(query, str) or not query.strip():
        raise HTTPException(status_code=422, detail="query is required")
    return {"results": await retrieve(query)}

@app.post("/approvals/{incident_id}")
def approve(incident_id: str, request: ApprovalRequest):
    result = decide_approval(incident_id, request.approved, request.reviewer, request.comment)
    if result is None:
        raise HTTPException(status_code=404, detail="No pending approval for this incident")
    trace_event({"incident_id": incident_id, "event": result["status"], "reviewer": request.reviewer})
    return {"incident_id": incident_id, **result, "note": "Decision persisted. This demo does not execute infrastructure actions."}

@app.get("/memory/{incident_id}")
def memory(incident_id: str):
    item = get_incident(incident_id)
    if not item:
        raise HTTPException(status_code=404, detail="Incident not found")
    return item
