import json
import sys

from backend.db import database as db
import backend.agents  # noqa: F401
from backend.agents.registry import get_agent

if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    company = sys.argv[1] if len(sys.argv) > 1 else "wipro"
    fy = sys.argv[2] if len(sys.argv) > 2 else "FY2024-25"
    db.init_db()
    v = get_agent("verification").run(None, {"company": company, "fy": fy})
    print("CONFLICTS FOUND:", v["conflicts"], "(showing up to 8)")
    for d in v["details"][:8]:
        print(json.dumps(d, indent=1, ensure_ascii=False))
    c = get_agent("compliance").run(None, {"company": company, "fy": fy})
    print("\nCOMPLIANCE")
    for f in c["findings"]:
        print(f["id"], f["status"], "-", f["requirement"])
