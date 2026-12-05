import json
import sys

from backend.db import database as db
import backend.agents  # noqa: F401
from backend.agents.registry import get_agent

if __name__ == "__main__":
    company = sys.argv[1] if len(sys.argv) > 1 else "wipro"
    fy = sys.argv[2] if len(sys.argv) > 2 else "FY2024-25"
    db.init_db()
    out = get_agent("calculation").run(None, {"company": company, "fy": fy})
    for r in out["results"]:
        print(json.dumps(r, indent=2))
