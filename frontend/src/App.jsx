import { useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const sample = {incident_id:"INC-DEMO-001",service:"payment-service",summary:"Elevated payment failures after a deployment",severity:"high",logs:["ERROR payment gateway timeout","WARN retry queue growing"],metrics:{error_rate:0.18,p95_latency_ms:1800,cpu:72}};

export default function App() {
  const [incident,setIncident] = useState(JSON.stringify(sample,null,2));
  const [result,setResult] = useState(null);
  const [message,setMessage] = useState("");
  const [busy,setBusy] = useState(false);
  async function analyze(e) {
    e.preventDefault(); setBusy(true); setMessage(""); setResult(null);
    try {
      const response = await fetch(API+"/incidents/analyze",{method:"POST",headers:{"Content-Type":"application/json"},body:incident});
      const body = await response.json();
      if (!response.ok) throw new Error(body.detail || "Request failed");
      setResult(body);
    } catch (err) { setMessage(err.message + " — check that the API is running and CORS is configured."); }
    finally { setBusy(false); }
  }
  async function approve(approved) {
    setBusy(true);
    try {
      const response = await fetch(API+"/approvals/"+result.incident_id,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({approved,reviewer:"demo-reviewer",comment:"Reviewed in local demo"})});
      const body = await response.json();
      if (!response.ok) throw new Error(body.detail || "Approval failed");
      setResult({...result,approval_result:body,approval_status:body.status});
    } catch(err) { setMessage(err.message); }
    finally { setBusy(false); }
  }
  return <main className="shell">
    <header><div className="eyebrow">LOCAL-FIRST MULTI-AGENT CAPSTONE</div><h1>Incident Response Console</h1><p>Investigate synthetic incidents with cooperating agents and a human approval checkpoint.</p></header>
    <section className="layout">
      <form className="panel" onSubmit={analyze}><h2>Incident payload</h2><p className="muted">Edit the JSON or use the sample payment incident.</p><textarea value={incident} onChange={e=>setIncident(e.target.value)} spellCheck="false"/><button disabled={busy}>{busy?"Working…":"Run agent workflow"}</button>{message&&<p className="error">{message}</p>}</form>
      <section className="panel"><h2>Agent results</h2>{!result?<p className="muted">Submit an incident to see the plan, diagnosis, runbook and recommendation.</p>:<>
        <div className="status">Approval: {result.approval_status}</div>
        <h3>Orchestrator plan</h3><ol>{result.plan.map(x=><li key={x}>{x}</li>)}</ol>
        <h3>Diagnostic Agent</h3><ul>{result.diagnostic_agent.signals.map(x=><li key={x}>{x}</li>)}</ul>
        <h3>Resolution Agent</h3><p>{result.resolution_agent.recommendation}</p><blockquote>{result.resolution_agent.runbook.content}</blockquote>
        {result.approval_status==="pending"&&<div className="approval"><strong>Human approval required</strong><p>Proposed action: {result.resolution_agent.proposed_action}</p><button type="button" onClick={()=>approve(true)} disabled={busy}>Approve mock action</button><button className="secondary" type="button" onClick={()=>approve(false)} disabled={busy}>Reject</button></div>}
        {result.approval_result&&<p className="status">{result.approval_result.status} — simulation only</p>}
      </>}</section>
    </section><footer>Demo uses synthetic data. No production infrastructure is accessed or modified.</footer>
  </main>;
}