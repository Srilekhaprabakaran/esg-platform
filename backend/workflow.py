

import glob
import json
import os

from backend.db import database as db
from backend.agents.base import audit
import backend.agents  # noqa: F401
from backend.agents.registry import get_agent


def _save(wid, state, status=None, last=None):
    sets = ["state_json=?"]
    args = [json.dumps(state, default=str)]

    if status:
        sets.append("status=?")
        args.append(status)
        if status == "completed":
            sets.append("finished_at=datetime('now')")

    if last:
        sets.append("last_completed_step=?")
        args.append(last)

    args.append(wid)

    db.execute(
        "UPDATE workflows SET " + ", ".join(sets) + " WHERE id=?",
        tuple(args)
    )


def _payload(step, params, state, workflow_id=None):
    company = params["company"]
    fy = params["fy"]
    results = state["results"]
    questionnaire = params.get("questionnaire")

    if step == "document_extraction":
        return {
            "paths": params.get("paths", []),
            "company": company,
            "fy": fy
        }

    if step == "esg_mapping":
        return {
            "questionnaire_path": questionnaire,
            "fy": fy,
            "limit": params.get("limit"),
            "company": company,
            "workflow_id": workflow_id
        }

    if step == "report_generation":
        return {
            "company": company,
            "fy": fy,
            "questionnaire": (
                os.path.basename(questionnaire)
                if questionnaire else None
            ),
            "calc": results.get("calculation", {}).get("results", []),
            "conflicts": results.get("verification", {}).get("details", []),
            "compliance": results.get("compliance", {}).get("findings", []),
            "plan": state.get("plan_detail", []),
            "workflow_id": workflow_id
        }

    return {
        "company": company,
        "fy": fy
    }


def default_paths():
    patterns = (
        "data/pdfs/*.pdf",
        "data/excel/*.xlsx",
        "data/word/*.docx"
    )

    return [
        os.path.abspath(path)
        for pattern in patterns
        for path in sorted(glob.glob(pattern))
    ]


def run_workflow(objective, params, resume_id=None):
    if resume_id:
        rows = db.query(
            "SELECT * FROM workflows WHERE id=?",
            (resume_id,)
        )

        if not rows:
            raise ValueError("workflow %s not found" % resume_id)

        wid = resume_id
        state = json.loads(rows[0]["state_json"])
        params = state["params"]

        db.execute(
            "UPDATE workflows SET status='running' WHERE id=?",
            (wid,)
        )

        audit(
            wid,
            "orchestrator",
            "workflow_resumed",
            "workflow",
            wid,
            {
                "last_completed_step": rows[0]["last_completed_step"]
            }
        )

    else:
        state = {
            "params": params,
            "results": {},
            "completed": []
        }

        wid = db.execute(
            "INSERT INTO workflows(objective, status, state_json) "
            "VALUES (?, ?, ?)",
            (
                objective,
                "running",
                json.dumps(state, default=str)
            )
        )

        audit(
            wid,
            "orchestrator",
            "workflow_started",
            "workflow",
            wid,
            {"objective": objective}
        )

        try:
            plan = get_agent("planner").run(wid, {
                "objective": objective,
                "has_documents": bool(params.get("paths")),
                "has_questionnaire": bool(params.get("questionnaire"))
            })

            orchestration = get_agent("orchestrator").run(wid, {
                "objective": objective,
                "steps": plan["steps"]
            })

        except Exception as exc:
            _save(wid, state, status="failed")
            audit(
                wid,
                "orchestrator",
                "workflow_failed",
                "workflow",
                wid,
                {
                    "step": "planning",
                    "error": str(exc)[:300]
                }
            )

            return {
                "workflow_id": wid,
                "status": "failed",
                "failed_step": "planning",
                "error": str(exc)
            }

        state["plan_detail"] = plan["steps"]
        state["plan"] = [
            step["agent"] for step in plan["steps"]
        ]

        state["results"]["planner"] = plan
        state["results"]["orchestrator"] = orchestration

        state["completed"].extend([
            "planner",
            "orchestrator"
        ])

        _save(wid, state, last="orchestrator")

    for step in state["plan"]:
        if step in state["completed"]:
            continue

        try:
            output = get_agent(step).run(
                wid,
                _payload(step, params, state, wid)
            )

        except Exception as exc:
            _save(wid, state, status="failed")

            audit(
                wid,
                "orchestrator",
                "workflow_failed",
                "workflow",
                wid,
                {
                    "step": step,
                    "error": str(exc)[:300]
                }
            )

            return {
                "workflow_id": wid,
                "status": "failed",
                "failed_step": step,
                "error": str(exc)
            }

        state["results"][step] = output
        state["completed"].append(step)

        _save(wid, state, last=step)

        audit(
            wid,
            "orchestrator",
            "step_completed",
            "workflow",
            wid,
            {"step": step}
        )

    _save(wid, state, status="completed")

    audit(
        wid,
        "orchestrator",
        "workflow_completed",
        "workflow",
        wid
    )

    return {
        "workflow_id": wid,
        "status": "completed",
        "report": state["results"].get(
            "report_generation", {}
        ).get("path")
    }
