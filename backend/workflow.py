import glob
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
    if step == "web_search":
        return {"query": params["web_query"], "max_results": 3}
    if step == "web_scraping":
        urls = params.get("web_urls") or [x["url"] for x in r.get("web_search", {}).get("results", [])]
        return {"urls": urls, "company": c, "fy": fy}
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
            "has_questionnaire": bool(params.get("questionnaire")),
            "has_web_query": bool(params.get("web_query")),
            "has_web_urls": bool(params.get("web_urls"))})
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
