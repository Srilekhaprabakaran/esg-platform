from backend.db import database as db

AGENTS = {}


def register(cls):
    AGENTS[cls.name] = cls
    return cls


def get_agent(name):
    return AGENTS[name]()


def describe_all():
    out = []
    for name, cls in AGENTS.items():
        last = db.query(
            "SELECT status, ended_at FROM agent_runs WHERE agent_name=? ORDER BY id DESC LIMIT 1",
            (name,),
        )
        out.append({
            "name": name,
            "description": cls.description,
            "tools": cls.tools,
            "input_schema": cls.input_model.model_json_schema(),
            "output_schema": cls.output_model.model_json_schema(),
            "status": last[0]["status"] if last else "idle",
            "last_run": last[0]["ended_at"] if last else None,
        })
    return out
