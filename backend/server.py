from backend.agents.rag import search as rag_search

"""HTTP API for the dashboard. It does no ESG logic itself: it starts and resumes workflows through
backend.workflow.run_workflow and reads everything else from the database."""

import glob
import json
import os
import re
import secrets
import threading
import time
from typing import List, Optional

from fastapi import FastAPI, File, HTTPException, UploadFile, Depends, Header
from pydantic import BaseModel, Field

from backend.db import database as db
from backend import agents as _agents
from backend import llm  # noqa: F401
from backend.agents.base import inject_failure
from backend.agents.registry import AGENTS
from backend.workflow import run_workflow


UPLOAD_DIR = os.getenv("ESG_UPLOAD_DIR", "data/uploads")
MAX_UPLOAD_MB = 60
DEFAULT_OBJECTIVE = "Produce a sourced ESG report and auto-fill the questionnaire"



def require_admin(x_admin_key: Optional[str] = Header(default=None, alias="X-Admin-Key")):
    expected = os.getenv("ESG_ADMIN_KEY")
    if not expected or not x_admin_key or not secrets.compare_digest(x_admin_key, expected):
        raise HTTPException(status_code=401, detail="Admin authentication required")

app = FastAPI(title="ESG Intelligence Platform API")

from fastapi.middleware.cors import CORSMiddleware

_allowed_origins = [
    origin.strip()
    for origin in os.getenv("FRONTEND_URL", "").split(",")
    if origin.strip()
]

if _allowed_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=_allowed_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type", "X-Admin-Key"],
    )

_run_lock = threading.Lock()
_current = {"thread": None}


def rows(sql, params=()):
    return [dict(r) for r in db.query(sql, params)]


def _json(text, default):
    try:
        v = json.loads(text) if text else default
        return v if v is not None else default
    except Exception:
        return default


def parse_ids(text):
    if not text:
        return []
    try:
        v = json.loads(text)
        return [int(x) for x in v] if isinstance(v, list) else [int(v)]
    except Exception:
        return [int(x) for x in re.findall(r"\d+", str(text))]


@app.on_event("startup")
def _startup():
    db.init_db()
    os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.get("/health")
def health():
    return {"status": "ok", "agents": len(AGENTS), "database": db.DB_PATH}


@app.get("/agents")
def list_agents():
    out = []
    for name, cls in AGENTS.items():
        last = rows(
            "SELECT status, ended_at FROM agent_runs "
            "WHERE agent_name=? ORDER BY id DESC LIMIT 1",
            (name,)
        )
        stats = rows(
            "SELECT COUNT(*) AS runs, SUM(status='failed') AS failures "
            "FROM agent_runs WHERE agent_name=?",
            (name,)
        )[0]

        out.append({
            "name": name,
            "description": getattr(cls, "description", ""),
            "tools": ", ".join(getattr(cls, "tools", []) or []),
            "status": last[0]["status"] if last else "idle",
            "last_run": last[0]["ended_at"] if last else None,
            "runs": stats["runs"],
            "failures": stats["failures"] or 0,
            "max_retries": getattr(cls, "max_retries", None)
        })

    return out


@app.get("/workflows")
def list_workflows(limit: int = 50):
    return rows(
        "SELECT id, objective, status, created_at, finished_at "
        "FROM workflows ORDER BY id DESC LIMIT ?",
        (limit,)
    )


def _llm_totals(wid):
    r = rows(
        "SELECT COUNT(*) AS calls, "
        "COALESCE(SUM(prompt_tokens),0) AS prompt_tokens, "
        "COALESCE(SUM(completion_tokens),0) AS completion_tokens, "
        "COALESCE(SUM(cost_usd),0) AS cost_usd "
        "FROM llm_calls "
        "WHERE run_id IN (SELECT id FROM agent_runs WHERE workflow_id=?)",
        (wid,)
    )[0]
    return r


def _normalise_results(state):
    res = state.get("results") if isinstance(state.get("results"), dict) else {}
    out = dict(res)

    calc = out.get("calculation", out.get("calculations", []))
    calc = [calc] if isinstance(calc, dict) else (calc or [])
    out["calculation"] = [
        c if isinstance(c, dict) else {"name": str(c)}
        for c in calc
    ]

    conf = out.get("conflicts", [])
    conf = [conf] if isinstance(conf, dict) else (conf or [])
    fixed = []

    for c in conf:
        c = c if isinstance(c, dict) else {"reason": str(c)}
        c.setdefault("reason", "conflict")
        c.setdefault("values", [])
        fixed.append(c)

    out["conflicts"] = fixed

    comp = out.get("compliance", [])
    if isinstance(comp, dict):
        comp = comp.get("results", [comp])

    out["compliance"] = comp or []

    return out


@app.get("/workflows/{wid}")
def get_workflow(wid: int):
    r = rows("SELECT * FROM workflows WHERE id=?", (wid,))

    if not r:
        raise HTTPException(404, "Unknown workflow")

    w = r[0]
    state = _json(w.get("state_json"), {})

    runs = rows(
        "SELECT id, agent_name, attempt, status, duration_ms, "
        "started_at, ended_at, error "
        "FROM agent_runs WHERE workflow_id=? ORDER BY id",
        (wid,)
    )

    plan = state.get("plan") or []
    completed = state.get("completed") or state.get("done") or []

    if not plan:
        for x in runs:
            if x["agent_name"] not in plan:
                plan.append(x["agent_name"])

        completed = [
            a for a in plan
            if any(
                x["agent_name"] == a and x["status"] == "success"
                for x in runs
            )
        ]

    return {
        "id": w["id"],
        "objective": w["objective"],
        "status": w["status"],
        "created_at": w["created_at"],
        "finished_at": w["finished_at"],
        "last_completed_step": w.get("last_completed_step"),
        "plan": plan,
        "completed": completed,
        "runs": runs,
        "llm": _llm_totals(wid),
        "results": _normalise_results(state)
    }


class StartBody(BaseModel):
    company: str = "wipro"
    fy: str = "FY2024-25"
    questionnaire: str = "data/questionnaire/esg_questionnaire.xlsx"
    paths: List[str] = []
    limit: Optional[int] = None
    inject_failure: Optional[str] = None
    objective: str = DEFAULT_OBJECTIVE


def _busy():
    t = _current["thread"]
    return t is not None and t.is_alive()


def _launch(target, args):
    def runner():
        try:
            target(*args)
        except Exception as exc:
            print("workflow thread ended with error:", exc)

    t = threading.Thread(target=runner, daemon=True)
    _current["thread"] = t
    t.start()


@app.post("/workflows", dependencies=[Depends(require_admin)])
def start_workflow(body: StartBody):
    if _busy():
        raise HTTPException(
            409,
            "A workflow is already running. Wait for it to finish."
        )

    if body.inject_failure:
        if body.inject_failure not in AGENTS:
            raise HTTPException(400, "Unknown agent %r" % body.inject_failure)

        inject_failure(
            body.inject_failure,
            AGENTS[body.inject_failure].max_retries + 1
        )

    params = {
        "company": body.company,
        "fy": body.fy,
        "questionnaire": body.questionnaire,
        "limit": body.limit,
        "paths": body.paths
    }

    before = rows(
        "SELECT COALESCE(MAX(id),0) AS m FROM workflows"
    )[0]["m"]

    _launch(run_workflow, (body.objective, params))

    for _ in range(60):
        time.sleep(0.25)
        new = rows(
            "SELECT id FROM workflows WHERE id>? ORDER BY id LIMIT 1",
            (before,)
        )

        if new:
            return {
                "workflow_id": new[0]["id"],
                "status": "started"
            }

    return {"workflow_id": None, "status": "started"}


@app.post("/workflows/{wid}/resume", dependencies=[Depends(require_admin)])
def resume_workflow(wid: int):
    if not rows("SELECT 1 FROM workflows WHERE id=?", (wid,)):
        raise HTTPException(404, "Unknown workflow")

    if _busy():
        raise HTTPException(
            409,
            "A workflow is already running. Wait for it to finish."
        )

    _launch(run_workflow, (None, None, wid))

    return {"workflow_id": wid, "status": "resuming"}


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    name = os.path.basename(file.filename or "")
    name = re.sub(r"[^A-Za-z0-9._-]", "_", name)

    if not name.lower().endswith((".pdf", ".xlsx", ".docx")):
        raise HTTPException(
            400,
            "Only .pdf, .xlsx and .docx files are accepted"
        )

    data = await file.read()

    if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(
            413,
            "File is larger than %d MB" % MAX_UPLOAD_MB
        )

    os.makedirs(UPLOAD_DIR, exist_ok=True)

    path = os.path.join(UPLOAD_DIR, name).replace("\\", "/")

    with open(path, "wb") as f:
        f.write(data)

    return {"path": path, "bytes": len(data)}


def _evidence_for(ids):
    out = {}
    ids = sorted(set(ids))

    for i in range(0, len(ids), 500):
        chunk = ids[i:i + 500]

        for r in rows(
            "SELECT e.id, e.label, e.value, e.unit, e.fy, e.page, "
            "e.cell, e.boundary, d.filename "
            "FROM evidence e LEFT JOIN documents d "
            "ON d.id = e.document_id "
            "WHERE e.id IN (%s)" % ",".join("?" * len(chunk)),
            chunk
        ):
            out[r["id"]] = r

    return out


@app.get("/answers")
def list_answers(limit: int = 200, workflow_id: Optional[int] = None):
    if workflow_id is None:
        m = rows(
            "SELECT MAX(workflow_id) AS m FROM answers"
        )[0]["m"]
        workflow_id = m

    base = (
        "SELECT a.id AS answer_id, a.workflow_id, a.status, "
        "a.answer_value, a.answer_text, a.answer_unit, "
        "a.evidence_ids, a.confidence, a.reasoning, "
        "q.text AS question FROM answers a "
        "JOIN questions q ON q.id = a.question_id "
    )

    items = rows(
        base
        + (
            "WHERE a.workflow_id IS "
            if workflow_id is None
            else "WHERE a.workflow_id=? "
        )
        + "ORDER BY a.id LIMIT ?",
        (workflow_id, limit)
    )

    ev = _evidence_for([
        i for a in items for i in parse_ids(a["evidence_ids"])
    ])

    latest = {}

    for r in rows(
        "SELECT id, answer_id, reviewer, decision, comment, created_at "
        "FROM approvals ORDER BY id"
    ):
        latest[r["answer_id"]] = r

    for a in items:
        a["evidence"] = [
            ev[i]
            for i in parse_ids(a["evidence_ids"])
            if i in ev
        ]
        a["approval"] = latest.get(a["answer_id"])

    return items


class ApprovalBody(BaseModel):
    reviewer: str
    decision: str
    comment: str = ""


@app.post("/answers/{aid}/approval")
def approve(aid: int, body: ApprovalBody):
    if body.decision not in (
        "approved",
        "rejected",
        "needs_evidence"
    ):
        raise HTTPException(
            400,
            "decision must be approved, rejected or needs_evidence"
        )

    if not body.reviewer.strip():
        raise HTTPException(400, "A reviewer name is required")

    a = rows(
        "SELECT id, workflow_id FROM answers WHERE id=?",
        (aid,)
    )

    if not a:
        raise HTTPException(404, "Unknown answer")

    pid = db.execute(
        "INSERT INTO approvals(answer_id, reviewer, decision, comment) "
        "VALUES (?,?,?,?)",
        (aid, body.reviewer.strip(), body.decision, body.comment)
    )

    db.execute(
        "INSERT INTO audit_log(workflow_id, actor, action, entity, "
        "entity_id, detail_json) VALUES (?,?,?,?,?,?)",
        (
            a[0]["workflow_id"],
            body.reviewer.strip(),
            "answer_" + body.decision,
            "answer",
            aid,
            json.dumps({"comment": body.comment})
        )
    )

    return {"ok": True, "approval_id": pid}


@app.get("/approvals")
def list_approvals(limit: int = 200):
    return rows(
        "SELECT p.id, p.answer_id, p.reviewer, p.decision, "
        "p.comment, p.created_at, substr(q.text,1,100) AS question "
        "FROM approvals p "
        "LEFT JOIN answers a ON a.id=p.answer_id "
        "LEFT JOIN questions q ON q.id=a.question_id "
        "ORDER BY p.id DESC LIMIT ?",
        (limit,)
    )


@app.get("/audit")
def audit(limit: int = 200, workflow_id: Optional[int] = None):
    if workflow_id is None:
        return rows(
            "SELECT id, workflow_id, actor, action, entity, entity_id, "
            "detail_json, created_at FROM audit_log "
            "ORDER BY id DESC LIMIT ?",
            (limit,)
        )

    return rows(
        "SELECT id, workflow_id, actor, action, entity, entity_id, "
        "detail_json, created_at FROM audit_log "
        "WHERE workflow_id=? ORDER BY id DESC LIMIT ?",
        (workflow_id, limit)
    )


@app.get("/monitoring")
def monitoring():
    llm = rows(
        "SELECT COUNT(*) AS calls, "
        "COALESCE(SUM(prompt_tokens),0) AS prompt_tokens, "
        "COALESCE(SUM(completion_tokens),0) AS completion_tokens, "
        "COALESCE(SUM(cost_usd),0) AS cost_usd, "
        "COALESCE(SUM(CASE WHEN error IS NOT NULL "
        "AND error != '' THEN 1 ELSE 0 END),0) AS errors, "
        "COALESCE(ROUND(AVG(latency_ms)),0) AS avg_latency_ms, "
        "COALESCE(SUM(retries),0) AS retries "
        "FROM llm_calls"
    )[0]

    agents = rows(
        "SELECT agent_name, COUNT(*) AS runs, "
        "SUM(status='success') AS ok, "
        "SUM(status='failed') AS failed, "
        "COALESCE(ROUND(AVG(duration_ms)),0) AS avg_ms, "
        "MAX(attempt) AS max_attempt "
        "FROM agent_runs GROUP BY agent_name ORDER BY agent_name"
    )

    agent_errors = rows(
        "SELECT workflow_id, agent_name, attempt, "
        "substr(error,1,300) AS error, ended_at "
        "FROM agent_runs WHERE status='failed' "
        "ORDER BY id DESC LIMIT 20"
    )

    llm_errors = rows(
        "SELECT run_id, model, substr(error,1,300) AS error, created_at "
        "FROM llm_calls WHERE error IS NOT NULL AND error != '' "
        "ORDER BY id DESC LIMIT 20"
    )

    return {
        "llm": llm,
        "agents": agents,
        "agent_errors": agent_errors,
        "llm_errors": llm_errors
    }


@app.get("/scores")
def scores():
    """Reads the newest accuracy score report."""

    candidates = (
        glob.glob("data/**/*score*.json", recursive=True)
        + glob.glob("docs/*score*.json")
    )

    files = sorted(
        [p for p in candidates if os.path.isfile(p)],
        key=os.path.getmtime,
        reverse=True
    )

    for path in files:
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)

            if (
                isinstance(data, dict)
                and "extraction" in data
                and "autofill" in data
            ):
                data["_file"] = path
                return data

        except (OSError, json.JSONDecodeError):
            continue

    raise HTTPException(
        status_code=404,
        detail="No score report found. Run: python -m backend.scoring"
    )


class PublicAskBody(BaseModel):
    company: str = Field(min_length=1, max_length=150)
    fy: str = Field(min_length=1, max_length=30)
    question: str = Field(min_length=5, max_length=2000)
    boundary: Optional[str] = None


@app.post("/public/ask")
def public_ask(body: PublicAskBody):
    """Answer ESG questions using company, year and boundary-verified evidence."""

    company = body.company.strip()
    fy = body.fy.strip()
    question = body.question.strip()
    boundary = (body.boundary or "").strip() or None

    if boundary and boundary.lower() not in ("standalone", "consolidated"):
        raise HTTPException(
            status_code=400,
            detail="Boundary must be Standalone or Consolidated."
        )

    # Retrieve relevant evidence IDs.
    try:
        candidates = rag_search(
            question,
            company=company,
            fy=fy,
            boundary=boundary,
            k=100
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Evidence retrieval failed: " + str(exc)
        )

    candidate_ids = []
    for item in candidates or []:
        if not isinstance(item, dict):
            continue
        try:
            evidence_id = int(item.get("id"))
            if evidence_id not in candidate_ids:
                candidate_ids.append(evidence_id)
        except (TypeError, ValueError):
            continue

    if not candidate_ids:
        return {
            "status": "insufficient_evidence",
            "company": company,
            "fy": fy,
            "boundary": boundary,
            "question": question,
            "answer": "No relevant evidence was found for this question.",
            "confidence": 0.0,
            "reasoning": "Evidence retrieval returned no valid records.",
            "sources": []
        }

    # Verify all retrieved records against the database.
    placeholders = ",".join("?" for _ in candidate_ids)

    sql = f"""
        SELECT
            e.id,
            e.metric_key,
            e.label,
            e.value,
            e.unit,
            e.fy,
            e.boundary,
            e.facility,
            e.page,
            e.cell,
            e.confidence,
            e.snippet,
            d.filename,
            LOWER(TRIM(d.company)) AS company
        FROM evidence e
        JOIN documents d ON d.id = e.document_id
        WHERE e.id IN ({placeholders})
          AND LOWER(TRIM(d.company)) = LOWER(TRIM(?))
          AND TRIM(e.fy) = ?
          AND e.value IS NOT NULL
          AND (
              ? IS NULL
              OR LOWER(TRIM(e.boundary)) = LOWER(TRIM(?))
          )
    """

    try:
        verified_rows = rows(
            sql,
            tuple(candidate_ids) + (company, fy, boundary, boundary)
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Evidence verification failed: " + str(exc)
        )

    verified_by_id = {
        int(item["id"]): item
        for item in verified_rows
    }

    # Preserve RAG relevance order, but use database-verified records.
    evidence = [
        verified_by_id[eid]
        for eid in candidate_ids
        if eid in verified_by_id
    ]

    if not evidence:
        return {
            "status": "insufficient_evidence",
            "company": company,
            "fy": fy,
            "boundary": boundary,
            "question": question,
            "answer": "No verified evidence matches the selected company, year and reporting boundary.",
            "confidence": 0.0,
            "reasoning": "Database verification rejected the retrieved records.",
            "sources": []
        }

    # Never combine Standalone and Consolidated evidence.
    found_boundaries = {
        str(item["boundary"]).strip().lower()
        for item in evidence
        if item.get("boundary")
    }

    if not boundary and len(found_boundaries) > 1:
        return {
            "status": "boundary_required",
            "company": company,
            "fy": fy,
            "boundary": None,
            "question": question,
            "answer": "Both Standalone and Consolidated evidence are available. Please select the reporting boundary.",
            "confidence": 0.0,
            "reasoning": "Different reporting boundaries must be evaluated separately.",
            "sources": []
        }

    # Include verified evidence in the model prompt.
    evidence_lines = []

    for item in evidence:
        evidence_lines.append(
            "Evidence ID: {id}\n"
            "Metric label: {label}\n"
            "Metric key: {key}\n"
            "Value: {value}\n"
            "Unit: {unit}\n"
            "Financial year: {fy}\n"
            "Reporting boundary: {boundary}\n"
            "Source: {filename}\n"
            "Page: {page}".format(
                id=item["id"],
                label=item.get("label") or "",
                key=(
                    "water_consumption"
                    if "water consumption" in (item.get("label") or "").lower()
                    else item.get("metric_key") or ""
                ),
                value=item.get("value"),
                unit=item.get("unit") or "Not specified",
                fy=item.get("fy"),
                boundary=item.get("boundary") or "Not specified",
                filename=item.get("filename") or "",
                page=item.get("page") or "Not specified"
            )
        )

    system_prompt = """
You are an ESG evidence analyst.

Answer only from the supplied verified evidence.

STRICT RULES:
1. Never invent numerical values, units, years or citations.
2. Use only supplied evidence IDs.
3. Never mix Standalone and Consolidated records.
4. Water consumption and water withdrawal are DIFFERENT metrics.
   Never use a water withdrawal value to answer a water consumption question.
5. Match the metric label to the exact meaning of the user's question.
11. When a verified metric label explicitly says water consumption,
    treat it as water consumption even if the stored metric key is mislabeled.
6. Do not call different metrics conflicting evidence.
7. Only report conflicting_evidence when the SAME metric,
   same financial year, same unit and same reporting boundary
   have genuinely inconsistent values.
8. If the requested metric is not supported, use insufficient_evidence.
9. Include the reporting boundary in the answer.
10. Return valid JSON only.

Return this JSON structure:
{
  "status": "answered",
  "answer": "Evidence-based answer",
  "evidence_ids": [123],
  "confidence": 0.9,
  "reasoning": "Brief explanation"
}

Allowed statuses:
answered
insufficient_evidence
conflicting_evidence
"""

    user_prompt = (
        "Company: " + company + "\n"
        "Financial year: " + fy + "\n"
        "Reporting boundary: " + (boundary or "Not specified") + "\n"
        "Question: " + question + "\n\n"
        "Verified evidence:\n\n"
        + "\n\n".join(evidence_lines)
    )

    try:
        raw_result = llm.chat(
            [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            json_mode=True,
            temperature=0.0
        )

        result = json.loads(raw_result)

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="ESG answer generation failed: " + str(exc)
        )

    if not isinstance(result, dict):
        raise HTTPException(
            status_code=502,
            detail="Invalid response from the answer service."
        )

    status = str(result.get("status") or "insufficient_evidence").strip()

    if status not in (
        "answered",
        "insufficient_evidence",
        "conflicting_evidence"
    ):
        status = "insufficient_evidence"

    # Validate every model-selected evidence ID.
    selected_ids = []
    allowed_ids = {int(item["id"]) for item in evidence}

    raw_ids = result.get("evidence_ids", [])
    if not isinstance(raw_ids, list):
        raw_ids = []

    for value in raw_ids:
        try:
            eid = int(value)
        except (TypeError, ValueError):
            continue

        if eid in allowed_ids and eid not in selected_ids:
            selected_ids.append(eid)

    if status == "answered" and not selected_ids:
        status = "insufficient_evidence"

    if status == "conflicting_evidence" and len(selected_ids) < 2:
        status = "insufficient_evidence"

    try:
        confidence = max(
            0.0,
            min(1.0, float(result.get("confidence", 0.0)))
        )
    except (TypeError, ValueError):
        confidence = 0.0

    answer = str(result.get("answer") or "").strip()
    reasoning = str(result.get("reasoning") or "").strip()

    if status == "insufficient_evidence":
        answer = (
            "Insufficient evidence: the supplied report records "
            "do not establish a reliable answer to this question."
        )
        confidence = 0.0

    # Source information comes directly from verified database records.
    verified_by_id = {
        int(item["id"]): item
        for item in evidence
    }

    sources = []

    for eid in selected_ids:
        item = verified_by_id[eid]

        sources.append({
            "evidence_id": eid,
            "metric": item.get("label"),
            "metric_key": item.get("metric_key"),
            "value": item.get("value"),
            "unit": item.get("unit"),
            "financial_year": item.get("fy"),
            "boundary": item.get("boundary"),
            "filename": item.get("filename"),
            "page": item.get("page"),
            "cell": item.get("cell"),
            "confidence": item.get("confidence")
        })

    return {
        "status": status,
        "company": company,
        "fy": fy,
        "boundary": boundary,
        "question": question,
        "answer": answer,
        "confidence": confidence,
        "reasoning": reasoning,
        "sources": sources
    }
