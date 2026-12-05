import sys
import time

from backend.db import database as db
import backend.agents  # noqa: F401
from backend.agents.registry import get_agent

if __name__ == "__main__":
    paths = sys.argv[1:]
    if not paths:
        sys.exit("usage: python -m backend.check_extraction <file> [<file> ...]")
    db.init_db()
    t0 = time.time()
    out = get_agent("document_extraction").run(None, {"paths": paths})
    print(f"done in {time.time() - t0:.1f}s")
    print({k: v for k, v in out.items() if k != "documents"})
    for d in out["documents"]:
        print(d)
    ids = [d["document_id"] for d in out["documents"]]
    if ids:
        q = ",".join("?" * len(ids))
        stats = db.query(
            f"SELECT COUNT(*) n, SUM(fy IS NOT NULL) with_fy, SUM(unit IS NOT NULL) with_unit "
            f"FROM evidence WHERE document_id IN ({q})", ids)[0]
        print("rows:", stats["n"], "| with fy:", stats["with_fy"], "| with unit:", stats["with_unit"])
        print("Sample keyed rows from this run:")
        for r in db.query(
            f"SELECT metric_key, label, value, unit, fy, page, cell, confidence FROM evidence "
            f"WHERE metric_key IS NOT NULL AND document_id IN ({q}) LIMIT 15", ids):
            print(dict(r))
