
import json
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
            "SELECT e.id, e.label, e.value, e.unit, e.page, e.cell, d.filename "
            "FROM evidence e "
            "JOIN documents d ON d.id = e.document_id "
            "WHERE lower(trim(d.company)) = lower(trim(?)) "
            "AND e.fy = ? AND e.value IS NOT NULL",
            (data.company, data.fy)
        )]

        out = []
        for req in cfg["requirements"]:
            f = {
                "id": req["id"],
                "requirement": req["requirement"],
                "evidence_ids": []
            }

            if not req.get("applicable", True):
                f["status"] = "not_applicable"
            elif not req.get("material", True):
                f["status"] = "not_required_not_material"
            else:
                hits = [
                    r for r in rows
                    if any(
                        re.search(p, (r["label"] or "").lower())
                        for p in req["patterns"]
                    )
                ]

                if not hits:
                    f["status"] = "missing_disclosure"
                    f["action"] = (
                        "Escalate: request the disclosure or evidence from the data owner. "
                        "This is not yet a non-compliance finding."
                    )
                else:
                    f["evidence_ids"] = [h["id"] for h in hits[:5]]
                    f["status"] = "disclosed"

                    mx = req.get("max_value")
                    if mx is not None and any(h["value"] > mx for h in hits):
                        f["status"] = "non_compliant"
                        f["action"] = (
                            "Disclosed value exceeds the configured limit of %s" % mx
                        )

            out.append(f)
            audit(None, self.name, "compliance_finding", "requirement", None, f)

        return {"findings": out}
