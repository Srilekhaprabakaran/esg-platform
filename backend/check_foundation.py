from pydantic import BaseModel

from backend.db import database as db
from backend.agents.base import BaseAgent, inject_failure
from backend.agents.registry import describe_all


class In(BaseModel):
    text: str


class Out(BaseModel):
    upper: str


class DemoAgent(BaseAgent):
    name = "demo_check"
    description = "Temporary agent used only to test retries"
    input_model = In
    output_model = Out

    def execute(self, data, run_id):
        return {"upper": data.text.upper()}


if __name__ == "__main__":
    loaded = db.init_db()
    print("Database ready. Emission factor rows loaded:", loaded)
    agents = describe_all()
    print("Registered agents:", len(agents))
    for a in agents:
        print("  -", a["name"])
    inject_failure("demo_check", 1)
    print("Result after one injected failure:", DemoAgent().run(None, {"text": "esg"}))
    for r in db.query("SELECT agent_name, attempt, status, error FROM agent_runs ORDER BY id"):
        print(r["agent_name"], "attempt", r["attempt"], r["status"], (r["error"] or "")[:60])
