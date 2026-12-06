import json
import os

FILES = {}

FILES["backend/agents/verification.py"] = r'''import json
import re
from typing import List

from pydantic import BaseModel

from backend.calc.units import canon, convert, UnitError
from backend.db import database as db
from .base import BaseAgent
from .registry import register

STOP = {"total", "the", "of", "in", "number", "and", "for", "to", "by", "from", "with", "per",
        "details", "provide", "metric", "tonnes", "tonne", "megajoule", "kilolitres", "kilolitre"}
EST = re.compile(r"estimat|draft|provisional|projected|forecast", re.I)


def _est(r):
    return bool(EST.search((r["label"] or "") + " " + (r["cell"] or "")))


def _tokens(label):
    out = set()
    for t in re.findall(r"[a-z]+|\d+", (label or "").lower()):
        if t in STOP or t in ("estimated", "draft", "provisional", "projected", "forecast"):
            continue
        if len(t) > 2 or t.isdigit():
            out.add(t)
    return out


def _similar(a, b):
    if len(a) < 2 or len(b) < 2:
        return False
    return len(a & b) / min(len(a), len(b)) >= 0.8


class VerifyIn(BaseModel):
    company: str
    fy: str


class VerifyOut(BaseModel):
    conflicts: int = 0
    details: List[dict] = []


@register
class VerificationAgent(BaseAgent):
    name = "verification"
    description = "Detects conflicting values (value, unit, actual vs estimated) and escalates"
    tools = ["python", "sqlite"]
    input_model = VerifyIn
    output_model = VerifyOut

    def execute(self, data, run_id):
        rows = [dict(r) for r in db.query(
            "SELECT e.id, e.label, e.value, e.unit, e.page, e.cell, e.document_id, d.filename "
            "FROM evidence e JOIN documents d ON d.id = e.document_id "
            "WHERE lower(d.filename) LIKE ? AND e.fy = ? AND e.value IS NOT NULL",
            (data.company.lower() + "%", data.fy))]
        for r in rows:
            r["tok"] = _tokens(r["label"])
        db.execute("DELETE FROM conflicts WHERE reason LIKE 'verification:%' AND fy = ?", (data.fy,))
        found = []
        for i in range(len(rows)):
            a = rows[i]
            for j in range(i + 1, len(rows)):
                b = rows[j]
                if not _similar(a["tok"], b["tok"]):
                    continue
                if a["document_id"] == b["document_id"] and _est(a) == _est(b):
                    continue
                if a["value"] == int(a["value"]) and 1900 <= a["value"] <= 2100:
                    continue
                va, vb, reason = a["value"], b["value"], None
                ca, cb = canon(a["unit"]), canon(b["unit"])
                if ca and cb and ca != cb:
                    try:
                        vb = convert(vb, b["unit"], a["unit"])
                    except UnitError:
                        reason = "verification: unit mismatch (%s vs %s), cannot reconcile" % (a["unit"], b["unit"])
                if reason is None and abs(va - vb) > 0.01 * max(abs(va), abs(vb), 1e-9):
                    if _est(a) != _est(b):
                        reason = "verification: actual vs estimated value mismatch"
                    else:
                        reason = "verification: value mismatch across documents"
                if reason:
                    found.append((a, b, reason))
        stored = []
        for a, b, reason in found[:200]:
            vals = [{"evidence_id": x["id"], "value": x["value"], "unit": x["unit"], "source": x["filename"],
                     "location": ("p%s" % x["page"]) if x["page"] else x["cell"],
                     "type": "estimated" if _est(x) else "actual", "label": (x["label"] or "")[:80]}
                    for x in (a, b)]
            res = ("Estimate excluded from calculations; request the actual figure from the data owner"
                   if "estimated" in reason else
                   "Source confirmation requested from data owner; no value selected")
            db.execute(
                "INSERT INTO conflicts(workflow_id, metric_key, fy, values_json, reason, status, resolution) "
                "VALUES (?,?,?,?,?,?,?)",
                (None, None, data.fy, json.dumps(vals), reason, "escalated", res))
            stored.append({"reason": reason, "values": vals})
        stored.sort(key=lambda d: 0 if "estimated" in d["reason"] else 1)
        return {"conflicts": len(found), "details": stored[:15]}
'''

FILES["data/compliance/frameworks.json"] = json.dumps({
    "note": "Edit this file. applicable and material must be confirmed by the reporting entity. "
            "A max_value rule is optional and must come from the regulation or company policy.",
    "framework": "BRSR (SEBI) Principle 6 - environment",
    "requirements": [
        {"id": "P6-E1", "requirement": "Total energy consumption", "patterns": ["total energy consumed"],
         "applicable": True, "material": True},
        {"id": "P6-E2", "requirement": "Scope 1 GHG emissions", "patterns": ["scope 1 emissions"],
         "applicable": True, "material": True},
        {"id": "P6-E3", "requirement": "Scope 2 GHG emissions", "patterns": ["scope 2 emissions"],
         "applicable": True, "material": True},
        {"id": "P6-E4", "requirement": "Water withdrawal", "patterns": ["water withdrawal"],
         "applicable": True, "material": True},
        {"id": "P6-E5", "requirement": "Waste generated", "patterns": ["total waste generated", "plastic waste"],
         "applicable": True, "material": True},
        {"id": "P6-L1", "requirement": "Scope 3 GHG emissions", "patterns": ["scope 3 emissions"],
         "applicable": True, "material": False},
    ]}, indent=2)

FILES["backend/agents/compliance.py"] = r'''import json
import re
from typing import List

from pydantic import BaseModel

from backend.db import database as db
from .base import BaseAgent, audit
from .registry import register

CONFIG = "data/compliance/frameworks.json"


class CompIn(BaseModel):
    company: str
    fy: str


class CompOut(BaseModel):
    findings: List[dict] = []


@register
class ComplianceAgent(BaseAgent):
    name = "compliance"
    description = "Separates missing disclosure from non-compliance after applicability and materiality checks"
    tools = ["rules"]
    input_model = CompIn
    output_model = CompOut

    def execute(self, data, run_id):
        cfg = json.load(open(CONFIG, encoding="utf-8"))
        rows = [dict(r) for r in db.query(
            "SELECT e.id, e.label, e.value, e.unit, e.page, e.cell, d.filename FROM evidence e "
            "JOIN documents d ON d.id = e.document_id WHERE lower(d.filename) LIKE ? AND e.fy = ? "
            "AND e.value IS NOT NULL", (data.company.lower() + "%", data.fy))]
        out = []
        for req in cfg["requirements"]:
            f = {"id": req["id"], "requirement": req["requirement"], "evidence_ids": []}
            if not req.get("applicable", True):
                f["status"] = "not_applicable"
            elif not req.get("material", True):
                f["status"] = "not_required_not_material"
            else:
                hits = [r for r in rows if any(re.search(p, (r["label"] or "").lower()) for p in req["patterns"])]
                if not hits:
                    f["status"] = "missing_disclosure"
                    f["action"] = ("Escalate: request the disclosure or evidence from the data owner. "
                                   "This is not yet a non-compliance finding.")
                else:
                    f["evidence_ids"] = [h["id"] for h in hits[:5]]
                    f["status"] = "disclosed"
                    mx = req.get("max_value")
                    if mx is not None and any(h["value"] > mx for h in hits):
                        f["status"] = "non_compliant"
                        f["action"] = "Disclosed value exceeds the configured limit of %s" % mx
            out.append(f)
            audit(None, self.name, "compliance_finding", "requirement", None, f)
        return {"findings": out}
'''

FILES["backend/check_verify.py"] = r'''import json
import sys

from backend.db import database as db
import backend.agents  # noqa: F401
from backend.agents.registry import get_agent

if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    company = sys.argv[1] if len(sys.argv) > 1 else "wipro"
    fy = sys.argv[2] if len(sys.argv) > 2 else "FY2024-25"
    db.init_db()
    v = get_agent("verification").run(None, {"company": company, "fy": fy})
    print("CONFLICTS FOUND:", v["conflicts"], "(showing up to 8)")
    for d in v["details"][:8]:
        print(json.dumps(d, indent=1, ensure_ascii=False))
    c = get_agent("compliance").run(None, {"company": company, "fy": fy})
    print("\nCOMPLIANCE")
    for f in c["findings"]:
        print(f["id"], f["status"], "-", f["requirement"])
'''

FILES["backend/agents/__init__.py"] = r'''from backend.agents import all_agents  # noqa: F401
from backend.agents import document_extraction  # noqa: F401
from backend.agents import rag  # noqa: F401
from backend.agents import esg_mapping  # noqa: F401
from backend.agents import calculation  # noqa: F401
from backend.agents import verification  # noqa: F401
from backend.agents import compliance  # noqa: F401
'''

for path, content in FILES.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("wrote", path, len(content), "bytes")
print("Done 4c.")