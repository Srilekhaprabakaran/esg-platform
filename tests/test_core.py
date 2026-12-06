import os
import tempfile

os.environ["ESG_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")

import pytest
from pydantic import BaseModel

from backend.db import database as db
from backend.calc.units import convert, canon, UnitError
from backend.agents.calculation import _single
from backend.agents.verification import _pair_ok, _tokens
from backend.agents.base import BaseAgent, inject_failure
from backend.scoring import close

db.init_db()


def row(label, value, cell=None, fname="a.xlsx", unit="tCO2e", rid=1):
    return {"id": rid, "label": label, "value": value, "unit": unit, "page": None,
            "cell": cell, "filename": fname}


def vrow(label, cell=None):
    return {"label": label, "cell": cell, "tok": _tokens(label)}


def test_unit_aliases():
    assert canon("Megajoule") == "MJ"
    assert canon("kilolitres") == "kL"
    assert canon("metric tonnes") == "tonne"


def test_energy_conversion():
    assert convert(3.6, "MJ", "kWh") == pytest.approx(1.0)
    assert convert(1, "MWh", "kWh") == pytest.approx(1000.0)
    assert convert(3600, "MJ", "MWh") == pytest.approx(1.0)


def test_unknown_unit_raises():
    with pytest.raises(UnitError):
        convert(1, "furlong", "kWh")


def test_estimate_excluded_with_note():
    chosen, err = _single([row("Scope 2 emissions", 100.0, "Emissions!B5"),
                           row("Scope 2 emissions (ESTIMATED draft)", 120.0, "Draft_Estimates!B4", rid=2)])
    assert err is None
    assert chosen["value"] == 100.0
    assert len(chosen["_notes"]) == 1


def test_only_estimates_blocked():
    chosen, err = _single([row("Scope 2 emissions (ESTIMATED draft)", 120.0, "Draft_Estimates!B4")])
    assert chosen is None and "estimated" in err


def test_conflicting_actuals_blocked():
    chosen, err = _single([row("Scope 2 emissions", 100.0),
                           row("Scope 2 emissions", 150.0, fname="b.pdf", rid=2)])
    assert chosen is None and "conflicting" in err


def test_pair_actual_vs_estimate():
    assert _pair_ok(vrow("Scope 2 emissions"),
                    vrow("Scope 2 emissions (ESTIMATED draft)", "Draft_Estimates!B4"))


def test_pair_rejects_non_hazardous():
    assert not _pair_ok(vrow("Other hazardous waste"), vrow("Other Non-hazardous waste generated"))


def test_pair_rejects_labels_ending_in_numbers():
    assert not _pair_ok(vrow("Sexual Harassment 195 36 - 182"), vrow("Sexual harassment"))


class _In(BaseModel):
    text: str


class _Out(BaseModel):
    upper: str


class DemoAgent(BaseAgent):
    name = "demo_test"
    input_model = _In
    output_model = _Out

    def execute(self, data, run_id):
        return {"upper": data.text.upper()}


def test_retry_after_injected_failure():
    inject_failure("demo_test", 1)
    assert DemoAgent().run(None, {"text": "esg"}) == {"upper": "ESG"}
    st = [r["status"] for r in db.query(
        "SELECT status FROM agent_runs WHERE agent_name='demo_test' ORDER BY id")]
    assert st == ["failed", "success"]


def test_close_tolerance():
    assert close(100.0, 100.4)
    assert not close(100.0, 102.0)
    assert not close(None, 1.0)