import json
import time
import traceback
from datetime import datetime, timezone

from pydantic import BaseModel

from backend.db import database as db


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class InjectedFailure(RuntimeError):
    pass


class AgentError(RuntimeError):
    pass


def inject_failure(agent_name, times=1):
    """Make an agent fail on purpose, used to demonstrate recovery."""
    db.execute(
        "INSERT OR REPLACE INTO failure_injections(agent_name, remaining) VALUES (?,?)",
        (agent_name, times),
    )


def _maybe_fail(agent_name):
    rows = db.query("SELECT remaining FROM failure_injections WHERE agent_name=?", (agent_name,))
    if rows and rows[0]["remaining"] > 0:
        db.execute(
            "UPDATE failure_injections SET remaining = remaining - 1 WHERE agent_name=?",
            (agent_name,),
        )
        raise InjectedFailure(f"Injected test failure in {agent_name}")


def audit(workflow_id, actor, action, entity=None, entity_id=None, detail=None):
    db.execute(
        "INSERT INTO audit_log(workflow_id, actor, action, entity, entity_id, detail_json) "
        "VALUES (?,?,?,?,?,?)",
        (workflow_id, actor, action, entity, entity_id, json.dumps(detail or {}, default=str)),
    )


class BaseAgent:
    name = "base"
    description = ""
    input_model = BaseModel
    output_model = BaseModel
    tools = []
    max_retries = 2          # total attempts = max_retries + 1

    def execute(self, data, run_id):
        raise NotImplementedError

    def run(self, workflow_id, payload):
        data = self.input_model(**payload)
        last_error = None
        for attempt in range(1, self.max_retries + 2):
            started = time.time()
            run_id = db.execute(
                "INSERT INTO agent_runs(workflow_id, agent_name, attempt, status, input_json, started_at) "
                "VALUES (?,?,?,?,?,?)",
                (workflow_id, self.name, attempt, "running",
                 json.dumps(payload, default=str)[:20000], now()),
            )
            audit(workflow_id, self.name, "agent_started", "agent_run", run_id, {"attempt": attempt})
            try:
                _maybe_fail(self.name)
                result = self.execute(data, run_id)
                validated = self.output_model(**result).model_dump()
                db.execute(
                    "UPDATE agent_runs SET status='success', output_json=?, ended_at=?, duration_ms=? WHERE id=?",
                    (json.dumps(validated, default=str)[:50000], now(),
                     int((time.time() - started) * 1000), run_id),
                )
                audit(workflow_id, self.name, "agent_finished", "agent_run", run_id)
                return validated
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                db.execute(
                    "UPDATE agent_runs SET status='failed', error=?, ended_at=?, duration_ms=? WHERE id=?",
                    (f"{type(exc).__name__}: {exc}\n{traceback.format_exc()[-1500:]}", now(),
                     int((time.time() - started) * 1000), run_id),
                )
                audit(workflow_id, self.name, "agent_failed", "agent_run", run_id,
                      {"attempt": attempt, "error": str(exc)})
                time.sleep(0.5)
        raise AgentError(f"{self.name} failed after {self.max_retries + 1} attempts: {last_error}")
