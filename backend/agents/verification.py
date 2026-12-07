

import json
import re
from typing import List

from pydantic import BaseModel, Field

from backend.calc.units import canon, convert, UnitError
from backend.db import database as db
from .base import BaseAgent
from .registry import register

STOP = {
    "total", "the", "of", "in", "number", "and", "for", "to", "by",
    "from", "with", "per", "details", "provide", "metric", "tonnes",
    "tonne", "megajoule", "kilolitres", "kilolitre"
}

EST = re.compile(r"estimat|draft|provisional|projected|forecast", re.I)


def _est(r):
    return bool(EST.search((r["label"] or "") + " " + (r["cell"] or "")))


def _tokens(label):
    out = set()
    for t in re.findall(r"[a-z]+|\d+", (label or "").lower()):
        if t in STOP or t in (
            "estimated", "draft", "provisional", "projected", "forecast"
        ):
            continue
        if len(t) > 2 or t.isdigit():
            out.add(t)
    return out


def _pair_ok(a, b):
    ta, tb = a["tok"], b["tok"]

    if len(ta) < 2 or len(tb) < 2:
        return False

    for r in (a, b):
        if re.search(r"\d[\d,.]*\s*$", (r["label"] or "").strip()):
            return False

    if ("non" in ta) != ("non" in tb):
        return False

    if _est(a) or _est(b):
        return len(ta & tb) / min(len(ta), len(tb)) >= 0.8

    return len(ta & tb) / len(ta | tb) >= 0.7


class VerifyIn(BaseModel):
    company: str
    fy: str


class VerifyOut(BaseModel):
    conflicts: int = 0
    details: List[dict] = Field(default_factory=list)


@register
class VerificationAgent(BaseAgent):
    name = "verification"
    description = "Detects conflicting values (value, unit, actual vs estimated) and escalates"
    tools = ["python", "sqlite"]
    input_model = VerifyIn
    output_model = VerifyOut

    def execute(self, data, run_id):
        company = data.company.strip()

        rows = [dict(r) for r in db.query(
            "SELECT e.id, e.label, e.value, e.unit, e.page, e.cell, "
            "e.document_id, d.filename "
            "FROM evidence e "
            "JOIN documents d ON d.id = e.document_id "
            "WHERE lower(trim(d.company)) = lower(trim(?)) "
            "AND e.fy = ? AND e.value IS NOT NULL",
            (company, data.fy)
        )]

        for r in rows:
            r["tok"] = _tokens(r["label"])

        # Delete only this company's verification conflicts.
        # Legacy conflicts with company=NULL are preserved.
        db.execute(
            "DELETE FROM conflicts "
            "WHERE reason LIKE 'verification:%' "
            "AND lower(trim(company)) = lower(trim(?)) "
            "AND fy = ?",
            (company, data.fy)
        )

        found = []

        for i in range(len(rows)):
            a = rows[i]

            for j in range(i + 1, len(rows)):
                b = rows[j]

                if not _pair_ok(a, b):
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
                        reason = (
                            "verification: unit mismatch (%s vs %s), cannot reconcile"
                            % (a["unit"], b["unit"])
                        )

                if reason is None and abs(va - vb) > 0.01 * max(
                    abs(va), abs(vb), 1e-9
                ):
                    if _est(a) != _est(b):
                        reason = "verification: actual vs estimated value mismatch"
                    else:
                        reason = "verification: value mismatch across documents"

                if reason:
                    found.append((a, b, reason))

        stored = []

        for a, b, reason in found[:200]:
            vals = [
                {
                    "evidence_id": x["id"],
                    "value": x["value"],
                    "unit": x["unit"],
                    "source": x["filename"],
                    "location": ("p%s" % x["page"]) if x["page"] else x["cell"],
                    "type": "estimated" if _est(x) else "actual",
                    "label": (x["label"] or "")[:80]
                }
                for x in (a, b)
            ]

            res = (
                "Estimate excluded from calculations; request the actual figure from the data owner"
                if "estimated" in reason else
                "Source confirmation requested from data owner; no value selected"
            )

            db.execute(
                "INSERT INTO conflicts(workflow_id, metric_key, fy, values_json, "
                "reason, status, resolution, company) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (
                    None, None, data.fy, json.dumps(vals),
                    reason, "escalated", res, company
                )
            )

            stored.append({"reason": reason, "values": vals})

        stored.sort(
            key=lambda d: 0 if "estimated" in d["reason"] else 1
        )

        return {"conflicts": len(found), "details": stored[:15]}
