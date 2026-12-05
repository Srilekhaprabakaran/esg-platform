import os

FILES = {}

FILES["backend/calc/__init__.py"] = ""

FILES["backend/calc/units.py"] = r'''import re


class UnitError(ValueError):
    pass


_ALIAS = {
    "megajoule": "MJ", "megajoules": "MJ", "mj": "MJ", "gigajoule": "GJ", "gj": "GJ",
    "kwh": "kWh", "mwh": "MWh", "kilolitre": "kL", "kilolitres": "kL", "kiloliter": "kL",
    "kiloliters": "kL", "kl": "kL", "m3": "m3", "tonne": "tonne", "tonnes": "tonne",
    "metrictonne": "tonne", "metrictonnes": "tonne", "kg": "kg",
    "tco2e": "tCO2e", "tcoe": "tCO2e", "kgco2e": "kgCO2e",
}

_F = {
    ("MJ", "kWh"): 1 / 3.6, ("kWh", "MJ"): 3.6,
    ("MJ", "MWh"): 1 / 3600.0, ("MWh", "MJ"): 3600.0,
    ("GJ", "MJ"): 1000.0, ("MJ", "GJ"): 0.001,
    ("kWh", "MWh"): 0.001, ("MWh", "kWh"): 1000.0,
    ("GJ", "kWh"): 1000 / 3.6, ("GJ", "MWh"): 1000 / 3600.0,
    ("kL", "m3"): 1.0, ("m3", "kL"): 1.0,
    ("tonne", "kg"): 1000.0, ("kg", "tonne"): 0.001,
    ("tCO2e", "kgCO2e"): 1000.0, ("kgCO2e", "tCO2e"): 0.001,
}


def canon(u):
    if u is None:
        return None
    return _ALIAS.get(re.sub(r"[^a-z0-9]", "", str(u).lower()))


def convert(value, from_unit, to_unit):
    a, b = canon(from_unit), canon(to_unit)
    if a is None or b is None:
        raise UnitError("unknown unit: %r -> %r" % (from_unit, to_unit))
    if a == b:
        return value
    if (a, b) in _F:
        return value * _F[(a, b)]
    raise UnitError("no conversion %s -> %s" % (a, b))
'''

FILES["backend/agents/calculation.py"] = r'''import json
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
        "SELECT e.id, e.label, e.value, e.unit, e.page, e.cell, d.filename FROM evidence e "
        "JOIN documents d ON d.id = e.document_id WHERE lower(d.filename) LIKE ? AND e.fy = ? "
        "AND e.label LIKE ? AND e.value IS NOT NULL", (company.lower() + "%", fy, like))]


def _single(rows):
    if not rows:
        return None, "no evidence found"
    vals = [r["value"] for r in rows]
    lo, hi = min(vals), max(vals)
    if hi - lo > 0.005 * max(abs(hi), abs(lo), 1e-9):
        return None, "conflicting values, no value selected: " + ", ".join(
            "%s (%s)" % (r["value"], r["filename"]) for r in rows)
    return rows[0], None


def _factor(fid):
    r = db.query("SELECT * FROM emission_factors WHERE factor_id=? ORDER BY version DESC LIMIT 1", (fid,))
    return dict(r[0]) if r else None


def _save(run_id, name, inputs, fid, ver, formula, result, unit, ev_ids):
    db.execute(
        "INSERT INTO calculations(workflow_id, name, inputs_json, factor_id, factor_version, formula, "
        "result, unit, evidence_ids, run_id) VALUES (?,?,?,?,?,?,?,?,?,?)",
        (None, name, json.dumps(inputs), fid, ver, formula, result, unit, json.dumps(ev_ids), run_id))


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
        db.execute("DELETE FROM calculations WHERE name LIKE ?", (pre + "%",))
        out = []

        S1, e1 = _single(_rows(c, fy, "%Scope 1 emissions%"))
        S2, e2 = _single(_rows(c, fy, "%Scope 2 emissions%"))
        if S1 and S2:
            total = S1["value"] + S2["value"]
            ids = [S1["id"], S2["id"]]
            _save(run_id, pre + "scope1_plus_scope2", {"scope1": S1["value"], "scope2": S2["value"]},
                  None, None, "Scope1 + Scope2 (reported values)", total, "tCO2e", ids)
            out.append({"name": "scope1_plus_scope2", "status": "ok", "value": total, "unit": "tCO2e",
                        "formula": "Scope1 + Scope2 (reported values)", "evidence_ids": ids})
        else:
            out.append({"name": "scope1_plus_scope2", "status": "blocked",
                        "reason": "scope1: %s; scope2: %s" % (e1, e2)})

        A, eA = _single(_rows(c, fy, "%Total electricity consumption (A)%"))
        D, eD = _single(_rows(c, fy, "%Total electricity consumption (D)%"))
        f = _factor("grid_in_avg")
        if not (A and D):
            out.append({"name": "scope2_recomputed", "status": "blocked",
                        "reason": "electricity inputs: A: %s; D: %s" % (eA, eD)})
        elif not f or f["value"] is None:
            out.append({"name": "scope2_recomputed", "status": "blocked",
                        "reason": "emission factor grid_in_avg has no value. Enter it with: "
                                  "python -m backend.set_factor grid_in_avg <value> <year> <version>"})
        else:
            try:
                a_mwh = convert(A["value"], A["unit"], "MWh")
                d_mwh = convert(D["value"], D["unit"], "MWh")
            except UnitError as e:
                out.append({"name": "scope2_recomputed", "status": "blocked", "reason": str(e)})
                a_mwh = d_mwh = None
            if a_mwh is not None:
                fv = f["value"]
                market = d_mwh * fv
                location = (a_mwh + d_mwh) * fv
                ids = [A["id"], D["id"]]
                inputs = {"A_MWh": a_mwh, "D_MWh": d_mwh, "factor": fv, "factor_unit": f["unit"]}
                _save(run_id, pre + "scope2_market_recomputed", inputs, f["factor_id"], f["version"],
                      "D_MWh x grid factor", market, "tCO2e", ids)
                _save(run_id, pre + "scope2_location_recomputed", inputs, f["factor_id"], f["version"],
                      "(A_MWh + D_MWh) x grid factor", location, "tCO2e", ids)
                rep = S2["value"] if S2 else None
                var = lambda x: round(100.0 * (x - rep) / rep, 1) if rep else None
                note = ("Assumes (A) is renewable electricity with zero market-based emissions and (D) is "
                        "grid electricity. Compare with the reported Scope 2 and review.")
                out.append({"name": "scope2_market_recomputed", "status": "ok", "value": market,
                            "unit": "tCO2e", "formula": "D_MWh x grid factor", "factor_id": f["factor_id"],
                            "factor_version": f["version"], "reported_scope2": rep,
                            "variance_pct": var(market), "evidence_ids": ids, "note": note})
                out.append({"name": "scope2_location_recomputed", "status": "ok", "value": location,
                            "unit": "tCO2e", "formula": "(A_MWh + D_MWh) x grid factor",
                            "factor_id": f["factor_id"], "factor_version": f["version"],
                            "reported_scope2": rep, "variance_pct": var(location), "evidence_ids": ids,
                            "note": note})
        return {"results": out}
'''

FILES["backend/agents/__init__.py"] = r'''from backend.agents import all_agents  # noqa: F401
from backend.agents import document_extraction  # noqa: F401
from backend.agents import rag  # noqa: F401
from backend.agents import esg_mapping  # noqa: F401
from backend.agents import calculation  # noqa: F401
'''

for path, content in FILES.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("wrote", path, len(content), "bytes")
print("Done 4b part 1.")