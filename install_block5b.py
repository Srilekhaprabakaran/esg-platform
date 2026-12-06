import os

FILES = {}

FILES["backend/workflow.py"] = r'''import glob
import json
import os

from backend.db import database as db
from backend.agents.base import audit
import backend.agents  # noqa: F401
from backend.agents.registry import get_agent


def _save(wid, state, status=None, last=None):
    sets, args = ["state_json=?"], [json.dumps(state, default=str)]
    if status:
        sets.append("status=?")
        args.append(status)
        if status == "completed":
            sets.append("finished_at=datetime('now')")
    if last:
        sets.append("last_completed_step=?")
        args.append(last)
    args.append(wid)
    db.execute("UPDATE workflows SET " + ", ".join(sets) + " WHERE id=?", tuple(args))


def _payload(step, params, state):
    c, fy = params["company"], params["fy"]
    r = state["results"]
    q = params.get("questionnaire")
    if step == "document_extraction":
        return {"paths": params["paths"], "company": c}
    if step == "esg_mapping":
        return {"questionnaire_path": q, "fy": fy, "limit": params.get("limit"), "company": c}
    if step == "report_generation":
        return {"company": c, "fy": fy,
                "questionnaire": os.path.basename(q) if q else None,
                "calc": r.get("calculation", {}).get("results", []),
                "conflicts": r.get("verification", {}).get("details", []),
                "compliance": r.get("compliance", {}).get("findings", []),
                "plan": state.get("plan_detail", [])}
    return {"company": c, "fy": fy}


def default_paths():
    return [os.path.abspath(p) for pat in ("data/pdfs/*.pdf", "data/excel/*.xlsx", "data/word/*.docx")
            for p in sorted(glob.glob(pat))]


def run_workflow(objective, params, resume_id=None):
    if resume_id:
        row = db.query("SELECT * FROM workflows WHERE id=?", (resume_id,))
        if not row:
            raise ValueError("workflow %s not found" % resume_id)
        wid = resume_id
        state = json.loads(row[0]["state_json"])
        params = state["params"]
        db.execute("UPDATE workflows SET status='running' WHERE id=?", (wid,))
        audit(wid, "orchestrator", "workflow_resumed", "workflow", wid,
              {"last_completed_step": row[0]["last_completed_step"]})
    else:
        state = {"params": params, "results": {}, "completed": []}
        wid = db.execute("INSERT INTO workflows(objective, status, state_json) VALUES (?,?,?)",
                         (objective, "running", json.dumps(state, default=str)))
        audit(wid, "orchestrator", "workflow_started", "workflow", wid, {"objective": objective})
        plan = get_agent("planner").run(wid, {
            "objective": objective,
            "has_documents": bool(params.get("paths")),
            "has_questionnaire": bool(params.get("questionnaire"))})
        state["plan_detail"] = plan["steps"]
        state["plan"] = [s["agent"] for s in plan["steps"]]
        state["results"]["planner"] = plan
        state["completed"].append("planner")
        _save(wid, state, last="planner")

    for step in state["plan"]:
        if step in state["completed"]:
            continue
        try:
            out = get_agent(step).run(wid, _payload(step, params, state))
        except Exception as exc:  # noqa: BLE001
            _save(wid, state, status="failed")
            audit(wid, "orchestrator", "workflow_failed", "workflow", wid, {"step": step, "error": str(exc)[:300]})
            return {"workflow_id": wid, "status": "failed", "failed_step": step, "error": str(exc)}
        state["results"][step] = out
        state["completed"].append(step)
        _save(wid, state, last=step)
        audit(wid, "orchestrator", "step_completed", "workflow", wid, {"step": step})
    _save(wid, state, status="completed")
    audit(wid, "orchestrator", "workflow_completed", "workflow", wid)
    return {"workflow_id": wid, "status": "completed", "report": state["results"].get("report_generation", {}).get("path")}
'''

FILES["backend/check_workflow.py"] = r'''import argparse
import sys

from backend.db import database as db
from backend.agents.base import inject_failure
from backend.agents.registry import AGENTS
from backend.workflow import run_workflow, default_paths


def show(wid):
    print("\nAGENT RUNS for workflow", wid)
    for r in db.query("SELECT agent_name, attempt, status, duration_ms, error FROM agent_runs "
                      "WHERE workflow_id=? ORDER BY id", (wid,)):
        print("  %-20s attempt %s  %-8s %6s ms  %s" % (r["agent_name"], r["attempt"], r["status"],
                                                      r["duration_ms"], (r["error"] or "")[:70].replace("\n", " ")))
    c = db.query("SELECT COUNT(*) n, COALESCE(SUM(prompt_tokens),0) p, COALESCE(SUM(completion_tokens),0) o, "
                 "COALESCE(SUM(cost_usd),0) usd FROM llm_calls WHERE run_id IN "
                 "(SELECT id FROM agent_runs WHERE workflow_id=?)", (wid,))[0]
    print("LLM calls: %d | tokens in/out: %d / %d | cost USD: %.4f" % (c["n"], c["p"], c["o"], c["usd"]))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--company", default="wipro")
    r.add_argument("--fy", default="FY2024-25")
    r.add_argument("--questionnaire", default="data/questionnaire/esg_questionnaire.xlsx")
    r.add_argument("--limit", type=int, default=None)
    r.add_argument("--extract", action="store_true")
    r.add_argument("--fail", default=None)
    r.add_argument("--objective", default="Produce a sourced ESG report and auto-fill the questionnaire")
    s = sub.add_parser("resume")
    s.add_argument("id", type=int)
    a = ap.parse_args()
    db.init_db()
    if a.cmd == "run":
        if a.fail:
            inject_failure(a.fail, AGENTS[a.fail].max_retries + 1)
            print("Injected failure into", a.fail)
        params = {"company": a.company, "fy": a.fy, "questionnaire": a.questionnaire, "limit": a.limit,
                  "paths": default_paths() if a.extract else []}
        out = run_workflow(a.objective, params)
    else:
        out = run_workflow(None, None, resume_id=a.id)
    print(out)
    show(out["workflow_id"])
'''

for path, content in FILES.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("wrote", path, len(content), "bytes")
print("Done 5b.")