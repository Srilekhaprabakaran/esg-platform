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
    if len(sys.argv) < 3 or sys.argv[1] not in ("search", "scrape"):
        sys.exit('usage: python -m backend.check_web search "query"  |  python -m backend.check_web scrape URL [company]')
    db.init_db()
    if sys.argv[1] == "search":
        out = get_agent("web_search").run(None, {"query": sys.argv[2], "max_results": 5})
    else:
        company = sys.argv[3] if len(sys.argv) > 3 else "webtest"
        out = get_agent("web_scraping").run(None, {"urls": [sys.argv[2]], "company": company})
    print(json.dumps(out, indent=2, ensure_ascii=False))
