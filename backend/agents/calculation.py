
import json
import re
from typing import List

from pydantic import BaseModel

from backend.calc.units import convert, UnitError
from backend.db import database as db
from .base import BaseAgent
from .registry import register


class CalcIn(BaseModel):
    company: str
    fy: str


class CalcOut(BaseModel):
    results: List[dict] = []


def _rows(company, fy, like):
    return [dict(r) for r in db.query(
        "SELECT e.id, e.label, e.value, e.unit, e.page, e.cell, d.filename "
        "FROM evidence e "
        "JOIN documents d ON d.id = e.document_id "
        "WHERE lower(trim(d.company)) = lower(trim(?)) "
        "AND e.fy = ? "
        "AND e.label LIKE ? "
        "AND e.value IS NOT NULL",
        (company, fy, like)
    )]


EST = re.compile(r"estimat|draft|provisional|projected|forecast", re.I)


def _is_est(r):
    return bool(EST.search((r["label"] or "") + " " + (r["cell"] or "")))


def _single(rows):
    if not rows:
        return None, "no evidence found"

    actual = [r for r in rows if not _is_est(r)]
    est = [r for r in rows if _is_est(r)]

    if not actual:
        return None, "only estimated values found; actual figure requested"

    vals = [r["value"] for r in actual]
    lo, hi = min(vals), max(vals)

    if hi - lo > 0.005 * max(abs(hi), abs(lo), 1e-9):
        return None, "conflicting actual values, no value selected: " + ", ".join(
            "%s (%s)" % (r["value"], r["filename"]) for r in actual
        )

    chosen = dict(actual[0])

    chosen["_notes"] = [
        "estimated value %s (%s %s) excluded from the calculation and flagged for review; "
        "actual value %s used" % (
            e["value"],
            e["filename"],
            e["cell"] or ("p%s" % e["page"]),
            chosen["value"]
        )
        for e in est
        if abs(e["value"] - chosen["value"]) >
        0.005 * max(abs(e["value"]), abs(chosen["value"]), 1e-9)
    ]

    return chosen, None


def _factor(fid):
    r = db.query(
        "SELECT * FROM emission_factors "
        "WHERE factor_id=? ORDER BY version DESC LIMIT 1",
        (fid,)
    )
    return dict(r[0]) if r else None


def _save(run_id, name, inputs, fid, ver, formula, result, unit, ev_ids):
    db.execute(
        "INSERT INTO calculations(workflow_id, name, inputs_json, factor_id, "
        "factor_version, formula, result, unit, evidence_ids, run_id) "
        "VALUES (?,?,?,?,?,?,?,?,?,?)",
        (
            None, name, json.dumps(inputs), fid, ver, formula,
            result, unit, json.dumps(ev_ids), run_id
        )
    )


@register
class CalculationAgent(BaseAgent):
    name = "calculation"
    description = "Deterministic emission totals and Scope 2 recomputation with versioned emission factors"
    tools = ["python", "sqlite"]
    input_model = CalcIn
    output_model = CalcOut

    def execute(self, data, run_id):
        c, fy = data.company, data.fy
        pre = "%s:%s:" % (c, fy)

        db.execute(
            "DELETE FROM calculations WHERE name LIKE ?",
            (pre + "%",)
        )

        out = []

        S1, e1 = _single(_rows(c, fy, "%Scope 1 emissions%"))
        S2, e2 = _single(_rows(c, fy, "%Scope 2 emissions%"))

        if S1 and S2:
            total = S1["value"] + S2["value"]
            ids = [S1["id"], S2["id"]]

            _save(
                run_id, pre + "scope1_plus_scope2",
                {"scope1": S1["value"], "scope2": S2["value"]},
                None, None, "Scope1 + Scope2 (reported values)",
                total, "tCO2e", ids
            )

            out.append({
                "name": "scope1_plus_scope2",
                "status": "ok",
                "value": total,
                "unit": "tCO2e",
                "formula": "Scope1 + Scope2 (reported values)",
                "evidence_ids": ids,
                "notes": S1.get("_notes", []) + S2.get("_notes", [])
            })
        else:
            out.append({
                "name": "scope1_plus_scope2",
                "status": "blocked",
                "reason": "scope1: %s; scope2: %s" % (e1, e2)
            })

        A, eA = _single(
            _rows(c, fy, "%Total electricity consumption (A)%")
        )
        D, eD = _single(
            _rows(c, fy, "%Total electricity consumption (D)%")
        )

        f = _factor("grid_in_avg")

        if not (A and D):
            out.append({
                "name": "scope2_recomputed",
                "status": "blocked",
                "reason": "electricity inputs: A: %s; D: %s" % (eA, eD)
            })

        elif not f or f["value"] is None:
            out.append({
                "name": "scope2_recomputed",
                "status": "blocked",
                "reason": "emission factor grid_in_avg has no value. Enter it with: "
                          "python -m backend.set_factor grid_in_avg <value> <year> <version>"
            })

        else:
            try:
                a_mwh = convert(A["value"], A["unit"], "MWh")
                d_mwh = convert(D["value"], D["unit"], "MWh")

            except UnitError as e:
                out.append({
                    "name": "scope2_recomputed",
                    "status": "blocked",
                    "reason": str(e)
                })
                a_mwh = d_mwh = None

            if a_mwh is not None:
                fv = f["value"]
                market = d_mwh * fv
                location = (a_mwh + d_mwh) * fv
                ids = [A["id"], D["id"]]

                inputs = {
                    "A_MWh": a_mwh,
                    "D_MWh": d_mwh,
                    "factor": fv,
                    "factor_unit": f["unit"]
                }

                _save(
                    run_id, pre + "scope2_market_recomputed",
                    inputs, f["factor_id"], f["version"],
                    "D_MWh x grid factor", market, "tCO2e", ids
                )

                _save(
                    run_id, pre + "scope2_location_recomputed",
                    inputs, f["factor_id"], f["version"],
                    "(A_MWh + D_MWh) x grid factor",
                    location, "tCO2e", ids
                )

                rep = S2["value"] if S2 else None
                var = lambda x: round(
                    100.0 * (x - rep) / rep, 1
                ) if rep else None

                note = (
                    "Assumes (A) is renewable electricity with zero "
                    "market-based emissions and (D) is grid electricity. "
                    "Compare with the reported Scope 2 and review."
                )

                out.append({
                    "name": "scope2_market_recomputed",
                    "status": "ok",
                    "value": market,
                    "unit": "tCO2e",
                    "formula": "D_MWh x grid factor",
                    "factor_id": f["factor_id"],
                    "factor_version": f["version"],
                    "reported_scope2": rep,
                    "variance_pct": var(market),
                    "evidence_ids": ids,
                    "note": note
                })

                out.append({
                    "name": "scope2_location_recomputed",
                    "status": "ok",
                    "value": location,
                    "unit": "tCO2e",
                    "formula": "(A_MWh + D_MWh) x grid factor",
                    "factor_id": f["factor_id"],
                    "factor_version": f["version"],
                    "reported_scope2": rep,
                    "variance_pct": var(location),
                    "evidence_ids": ids,
                    "note": note
                })

        return {"results": out}
