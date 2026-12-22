import asyncio, json, time
from pathlib import Path
from app.agents import orchestrate
from .tasks import load_tasks

async def main():
    results=[]
    for task in load_tasks():
        start=time.perf_counter()
        try:
            state=await orchestrate(task)
            ok=bool(state.get("diagnosis",{}).get("summary") and state.get("resolution",{}).get("recommendation"))
            error=None
        except Exception as exc:
            ok=False; error=type(exc).__name__
        results.append({"task_id":task["id"],"success":ok,"latency_ms":round((time.perf_counter()-start)*1000,2),"error":error})
    report={"total":len(results),"successful":sum(x["success"] for x in results),
            "success_rate":sum(x["success"] for x in results)/len(results),
            "average_latency_ms":round(sum(x["latency_ms"] for x in results)/len(results),2),
            "estimated_cost_usd":None,"cost_note":"Local Ollama inference; monetary cost depends on host electricity and hardware. No cloud API billing is included.","tasks":results}
    Path("evaluation/results.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__=="__main__": asyncio.run(main())
