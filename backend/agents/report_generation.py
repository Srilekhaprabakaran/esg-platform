import os
from typing import List, Optional

from pydantic import BaseModel

from backend.db import database as db
from .base import BaseAgent
from .registry import register


def _c(s):
    return str("" if s is None else s).replace("|", "/").replace("\n", " ")


def _num(v):
    if v is None:
        return "-"
    if v != 0 and abs(v) < 0.01:
        return repr(v)
    return ("{:,.4f}".format(v)).rstrip("0").rstrip(".")


def _src(eid):
    r = db.query("SELECT d.filename, e.page, e.cell FROM evidence e JOIN documents d "
                 "ON d.id = e.document_id WHERE e.id=?", (eid,))
    if not r:
        return "missing evidence"
    r = r[0]
    return "%s %s" % (r["filename"], ("p%s" % r["page"]) if r["page"] else (r["cell"] or ""))


class RepIn(BaseModel):
    company: str
    fy: str
    questionnaire: Optional[str] = None
    calc: List[dict] = []
    conflicts: List[dict] = []
    compliance: List[dict] = []
    plan: List[dict] = []


class RepOut(BaseModel):
    path: str = ""
    answers: int = 0


@register
class ReportGenerationAgent(BaseAgent):
    name = "report_generation"
    description = "Builds the final report with a source reference for every figure"
    tools = ["python"]
    input_model = RepIn
    output_model = RepOut

    def execute(self, data, run_id):
        import json
        L = ["# ESG report: %s, %s" % (data.company, data.fy), "",
             "_All figures carry a source reference. Calculations were made in Python with versioned "
             "emission factors, not by an LLM._", ""]
        L += ["## Workflow plan", ""]
        for s in data.plan:
            L.append("- **%s**: %s" % (s.get("agent"), s.get("reason")))
        L += ["", "## Calculations", ""]
        for c in data.calc:
            if c.get("status") == "ok":
                L.append("- **%s**: %s %s. Formula: %s." % (c["name"], _num(c["value"]), c.get("unit", ""),
                                                           c.get("formula", "")))
                if c.get("factor_id"):
                    L.append("  - Emission factor: %s, version %s." % (c["factor_id"], c.get("factor_version")))
                if c.get("variance_pct") is not None:
                    L.append("  - Reported Scope 2: %s (variance %s%%)." % (_num(c.get("reported_scope2")),
                                                                            c["variance_pct"]))
                for n in c.get("notes", []):
                    L.append("  - Note: %s" % n)
                if c.get("note"):
                    L.append("  - Assumption: %s" % c["note"])
            else:
                L.append("- **%s**: blocked. %s" % (c.get("name"), c.get("reason")))
        L += ["", "## Conflicts escalated for review", ""]
        if not data.conflicts:
            L.append("None found.")
        for d in data.conflicts:
            L.append("- %s" % d.get("reason"))
            for v in d.get("values", []):
                L.append("  - %s %s (%s) at %s, %s" % (_num(v.get("value")), v.get("unit") or "",
                                                       v.get("type"), v.get("source"), v.get("location")))
        L += ["", "## Compliance status", "", "| Requirement | Status |", "|---|---|"]
        for f in data.compliance:
            L.append("| %s | %s |" % (_c(f.get("requirement")), f.get("status")))
        n_ans = 0
        if data.questionnaire:
            rows = db.query(
                "SELECT q.text, a.status, a.answer_value, a.answer_unit, a.confidence, a.evidence_ids "
                "FROM answers a JOIN questions q ON q.id = a.question_id WHERE q.questionnaire=? ORDER BY q.id",
                (data.questionnaire,))
            n_ans = len(rows)
            by = {}
            for r in rows:
                by[r["status"]] = by.get(r["status"], 0) + 1
            L += ["", "## Questionnaire answers (%d questions)" % n_ans, "",
                  "Status counts: " + ", ".join("%s %d" % (k, v) for k, v in sorted(by.items())), "",
                  "| Question | Answer | Source | Confidence |", "|---|---|---|---|"]
            for r in rows:
                ids = json.loads(r["evidence_ids"] or "[]")
                src = _src(ids[0]) if ids else "-"
                ans = ("%s %s" % (_num(r["answer_value"]), r["answer_unit"] or "")).strip() \
                    if r["status"] == "answered" else r["status"]
                L.append("| %s | %s | %s | %s |" % (_c(r["text"]), _c(ans), _c(src), r["confidence"]))
        os.makedirs("docs/reports", exist_ok=True)
        path = "docs/reports/%s_%s_report.md" % (data.company, data.fy)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(L) + "\n")
        return {"path": path, "answers": n_ans}
