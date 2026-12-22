from datetime import datetime, timezone
from pathlib import Path
import tempfile
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from .models import IncidentRequest, ApprovalRequest
from .agents import orchestrate
from .memory import save_incident, get_incident, audit
from .tracing import trace_event
from .rag.ingest import ingest_file, retrieve

app = FastAPI(title=settings.app_name, version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173","http://127.0.0.1:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
PENDING: dict[str, str] = {}

@app.get("/health")
async def health():
    return {"status":"ok","mode":"model-powered","model":settings.ollama_chat_model}

@app.post("/incidents/analyze")
async def analyze(request: IncidentRequest):
    try:
        state = await orchestrate(request.model_dump())
        diagnosis = state["diagnosis"].get("summary", "")
        resolution = state["resolution"]
        save_incident(request.incident_id, request.service, request.summary, diagnosis, resolution.get("recommendation",""))
        audit(request.incident_id, "analysis_completed", "system", diagnosis)
        if resolution.get("requires_approval"):
            PENDING[request.incident_id] = resolution.get("proposed_action","manual_review")
        trace_event({"incident_id":request.incident_id,"event":"analysis_completed","plan":state["plan"],
                     "retrieved_chunks":len(state.get("retrieved_context",[])),"timestamp":datetime.now(timezone.utc).isoformat()})
        return {"incident_id":request.incident_id,"plan":state["plan"],"diagnostic_agent":state["diagnosis"],
                "retrieved_context":state.get("retrieved_context",[]),"resolution_agent":resolution,
                "approval_status":"pending" if resolution.get("requires_approval") else "not_required"}
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception as exc:
        trace_event({"incident_id":request.incident_id,"event":"workflow_error","error":type(exc).__name__})
        raise HTTPException(status_code=503, detail="Model or retrieval service unavailable. Check local model and vector-store health.")

@app.post("/knowledge/ingest")
async def knowledge_ingest(file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".pdf",".md",".txt"}:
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
    if not isinstance(query,str) or not query.strip():
        raise HTTPException(status_code=422, detail="query is required")
    return {"results":await retrieve(query)}

@app.post("/approvals/{incident_id}")
def approve(incident_id: str, request: ApprovalRequest):
    if incident_id not in PENDING:
        raise HTTPException(status_code=404, detail="No pending high-risk action for this incident")
    action = PENDING.pop(incident_id)
    status = "approved_mock_execution" if request.approved else "rejected"
    audit(incident_id,status,request.reviewer,f"{action}: {request.comment}")
    trace_event({"incident_id":incident_id,"event":status,"reviewer":request.reviewer})
    return {"incident_id":incident_id,"action":action,"status":status,"note":"Simulation only: no infrastructure action was executed."}

@app.get("/memory/{incident_id}")
def memory(incident_id: str):
    item = get_incident(incident_id)
    if not item:
        raise HTTPException(status_code=404, detail="Incident not found")
    return item
