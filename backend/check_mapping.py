import json
import sys
import time

from backend.db import database as db
import backend.agents  # noqa: F401
from backend.agents.registry import get_agent

if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if len(sys.argv) < 3:
        sys.exit("usage: python -m backend.check_mapping <questionnaire.xlsx> <FY2024-25> [limit]")
    path, fy = sys.argv[1], sys.argv[2]
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else None
    db.init_db()
    t0 = time.time()
    out = get_agent("esg_mapping").run(None, {"questionnaire_path": path, "fy": fy, "limit": limit})
    print("done in %.1fs" % (time.time() - t0), out)
    rows = db.query(
        "SELECT q.text, a.status, a.answer_value, a.answer_unit, a.confidence, a.evidence_ids, a.reasoning "
        "FROM answers a JOIN questions q ON q.id = a.question_id ORDER BY a.id LIMIT 25")
    for r in rows:
        src = ""
        ids = json.loads(r["evidence_ids"] or "[]")
        if ids:
            e = db.query("SELECT d.filename, e.page, e.cell, e.label FROM evidence e "
                         "JOIN documents d ON d.id = e.document_id WHERE e.id=?", (ids[0],))[0]
            src = "%s %s | %s" % (e["filename"], ("p%s" % e["page"]) if e["page"] else (e["cell"] or ""), e["label"][:50])
        print("\nQ:", r["text"][:90])
        print("  ", r["status"], r["answer_value"], r["answer_unit"] or "", "conf", r["confidence"])
        print("   source:", src)
        print("   why:", (r["reasoning"] or "")[:140])
    c = db.query("SELECT COUNT(*) n, COALESCE(SUM(prompt_tokens),0) p, COALESCE(SUM(completion_tokens),0) c, "
                 "COALESCE(SUM(cost_usd),0) usd FROM llm_calls")[0]
    print("\nLLM calls:", c["n"], "| tokens in/out:", c["p"], "/", c["c"], "| cost USD: %.4f" % c["usd"])
