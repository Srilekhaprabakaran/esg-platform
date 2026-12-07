import json
import os
import statistics
import sys
import threading
import time

from backend.db import database as db
import backend.agents  # noqa: F401
from backend.agents.base import inject_failure
from backend.agents.registry import AGENTS
from backend.workflow import run_workflow

P = {"company": "wipro", "fy": "FY2024-25", "questionnaire": None, "limit": None, "paths": []}


def one():
    t = time.time()
    r = run_workflow("stress test", dict(P))
    return r, time.time() - t


def main(n):
    out = {}
    times, ok = [], 0
    for _ in range(n):
        r, dt = one()
        times.append(dt)
        ok += r["status"] == "completed"
    out["sequential"] = {"runs": n, "completed": ok, "avg_s": round(statistics.mean(times), 2),
                         "max_s": round(max(times), 2)}

    rec = {}
    for a in ["research", "calculation", "verification", "compliance", "report_generation"]:
        inject_failure(a, AGENTS[a].max_retries + 1)
        r, _ = one()
        failed_ok = r["status"] == "failed" and r.get("failed_step") == a
        r2 = run_workflow(None, None, resume_id=r["workflow_id"]) if r["status"] == "failed" else r
        rec[a] = {"failed_as_expected": failed_ok, "after_resume": r2["status"]}
    out["recovery"] = rec

    res, lock = [], threading.Lock()

    def worker():
        try:
            r, _ = one()
            st = r["status"]
        except Exception as e:  # noqa: BLE001
            st = "error: " + str(e)[:80]
        with lock:
            res.append(st)

    threads = [threading.Thread(target=worker) for _ in range(4)]
    t = time.time()
    for x in threads:
        x.start()
    for x in threads:
        x.join()
    out["concurrent"] = {"threads": 4, "results": res, "wall_s": round(time.time() - t, 2)}

    os.makedirs("docs", exist_ok=True)
    with open("docs/stress_test.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    db.init_db()
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 10)