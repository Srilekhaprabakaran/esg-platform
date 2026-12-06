import argparse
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
