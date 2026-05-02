from fastapi import FastAPI, HTTPException
from .run import execute_run, summarize_run
from .models import session_factory, Run

app = FastAPI(title="Deliverability Monitor", version="0.1.0")


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/runs")
def trigger_run():
    return {"run_id": execute_run()}


@app.get("/runs/{run_id}")
def get_run(run_id: str):
    out = summarize_run(run_id)
    if not out["by_esp"]:
        raise HTTPException(404, "no placements for run_id")
    return out


@app.get("/runs/latest")
def latest():
    Session = session_factory()
    with Session() as s:
        r = s.query(Run).order_by(Run.started_at.desc()).first()
        if not r:
            raise HTTPException(404, "no runs yet")
        return summarize_run(r.id)
