

import os
import tempfile

os.environ["ESG_DB"] = os.path.join(
    tempfile.mkdtemp(),
    "test.db"
)

import pytest
from pydantic import BaseModel

from backend.db import database as db
from backend.calc.units import convert, canon, UnitError
from backend.agents.calculation import _single
from backend.agents.verification import _pair_ok, _tokens
from backend.agents.base import BaseAgent, inject_failure
from backend.scoring import close

db.init_db()


def row(
    label,
    value,
    cell=None,
    fname="a.xlsx",
    unit="tCO2e",
    rid=1,
):
    return {
        "id": rid,
        "label": label,
        "value": value,
        "unit": unit,
        "page": None,
        "cell": cell,
        "filename": fname,
    }


def vrow(label, cell=None):
    return {
        "label": label,
        "cell": cell,
        "tok": _tokens(label),
    }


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
    chosen, err = _single([
        row("Scope 2 emissions", 100.0, "Emissions!B5"),
        row(
            "Scope 2 emissions (ESTIMATED draft)",
            120.0,
            "Draft_Estimates!B4",
            rid=2,
        ),
    ])

    assert err is None
    assert chosen["value"] == 100.0
    assert len(chosen["_notes"]) == 1


def test_only_estimates_blocked():
    chosen, err = _single([
        row(
            "Scope 2 emissions (ESTIMATED draft)",
            120.0,
            "Draft_Estimates!B4",
        )
    ])

    assert chosen is None
    assert "estimated" in err


def test_conflicting_actuals_blocked():
    chosen, err = _single([
        row("Scope 2 emissions", 100.0),
        row(
            "Scope 2 emissions",
            150.0,
            fname="b.pdf",
            rid=2,
        ),
    ])

    assert chosen is None
    assert "conflicting" in err


def test_pair_actual_vs_estimate():
    assert _pair_ok(
        vrow("Scope 2 emissions"),
        vrow(
            "Scope 2 emissions (ESTIMATED draft)",
            "Draft_Estimates!B4",
        ),
    )


def test_pair_rejects_non_hazardous():
    assert not _pair_ok(
        vrow("Other hazardous waste"),
        vrow("Other Non-hazardous waste generated"),
    )


def test_pair_rejects_labels_ending_in_numbers():
    assert not _pair_ok(
        vrow("Sexual Harassment 195 36 - 182"),
        vrow("Sexual harassment"),
    )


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
    # Record the latest ID before this test runs.
    previous = db.query(
        "SELECT COALESCE(MAX(id), 0) AS last_id "
        "FROM agent_runs WHERE agent_name=?",
        ("demo_test",),
    )[0]["last_id"]

    inject_failure("demo_test", 1)

    assert DemoAgent().run(None, {"text": "esg"}) == {
        "upper": "ESG"
    }

    rows = db.query(
        "SELECT status FROM agent_runs "
        "WHERE agent_name=? AND id>? ORDER BY id",
        ("demo_test", previous),
    )

    statuses = [r["status"] for r in rows]

    assert statuses == ["failed", "success"]


def test_close_tolerance():
    assert close(100.0, 100.4)
    assert not close(100.0, 102.0)
    assert not close(None, 1.0)


def test_permanent_failure_after_max_retries():
    from backend.agents.base import AgentError

    inject_failure("demo_test", 3)

    with pytest.raises(
        AgentError,
        match="failed after 3 attempts",
    ):
        DemoAgent().run(None, {"text": "esg"})

    rows = db.query(
        "SELECT status FROM agent_runs "
        "WHERE agent_name=? ORDER BY id DESC LIMIT 3",
        ("demo_test",),
    )

    assert [r["status"] for r in rows] == ["failed"] * 3


def test_agent_repeated_execution_10_times():
    agent = DemoAgent()

    for i in range(10):
        result = agent.run(None, {"text": f"esg{i}"})
        assert result["upper"] == f"ESG{i}"


def test_workflow_resume_skips_completed_steps(monkeypatch):
    import backend.workflow as wf

    calls = []

    class MockAgent:
        def __init__(self, name):
            self.name = name

        def run(self, wid, payload):
            calls.append(self.name)

            if self.name == "planner":
                return {
                    "steps": [
                        {"agent": "research"},
                        {"agent": "calculation"},
                    ]
                }

            if (
                self.name == "calculation"
                and calls.count("calculation") == 1
            ):
                raise RuntimeError("Simulated failure")

            return {"status": "ok"}

    monkeypatch.setattr(
        wf,
        "get_agent",
        lambda name: MockAgent(name),
    )

    params = {
        "company": "test",
        "fy": "FY2024-25",
        "questionnaire": None,
        "paths": [],
    }

    first = wf.run_workflow("Test recovery", params)

    assert first["status"] == "failed"
    assert first["failed_step"] == "calculation"

    wid = first["workflow_id"]

    second = wf.run_workflow(
        None,
        None,
        resume_id=wid,
    )

    assert second["status"] == "completed"
    assert calls.count("research") == 1
    assert calls.count("calculation") == 2
    assert calls.count("orchestrator") == 1
