import os
import csv

FILES = {}

FILES["backend/set_factor.py"] = r'''import csv
import datetime
import sys

from backend.db import database as db

P = "data/emission_factors/emission_factors.csv"

if __name__ == "__main__":
    if len(sys.argv) < 5:
        sys.exit("usage: python -m backend.set_factor <factor_id> <value> <year> <version>")
    fid, val, year, ver = sys.argv[1:5]
    float(val)
    with open(P, newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        cols, rows = rd.fieldnames, list(rd)
    hit = False
    for r in rows:
        if r["factor_id"] == fid:
            r["value"], r["year"], r["version"] = val, year, ver
            r["retrieved_on"] = datetime.date.today().isoformat()
            hit = True
    if not hit:
        sys.exit("factor_id not found in " + P)
    with open(P, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    db.init_db()
    print("updated", fid, "=", val, "(year %s, version %s)" % (year, ver))
'''

FILES["backend/check_calc.py"] = r'''import json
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
'''

for path, content in FILES.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("wrote", path, len(content), "bytes")

os.makedirs("data/emission_factors", exist_ok=True)
p = "data/emission_factors/emission_factors.csv"
cols = ["factor_id", "name", "value", "unit", "gas_basis", "publisher", "source_url", "year",
        "version", "retrieved_on", "notes"]
new = {
    "factor_id": "grid_in_avg",
    "name": "India grid weighted average emission factor (location-based)",
    "value": "", "unit": "tCO2/MWh", "gas_basis": "CO2",
    "publisher": "Central Electricity Authority (CEA), Ministry of Power, Government of India",
    "source_url": "https://cea.nic.in/wp-content/uploads/baseline/2026/09/User_Guide__Version_22.0.pdf",
    "year": "", "version": "CEA-CO2-Baseline-v22.0", "retrieved_on": "",
    "notes": "Value left empty on purpose: enter from the weighted average table in the CEA user guide.",
}
rows = []
if os.path.exists(p):
    with open(p, newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        cols, rows = rd.fieldnames, list(rd)
if not any(r.get("factor_id") == "grid_in_avg" for r in rows):
    rows.append({c: new.get(c, "") for c in cols})
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print("added grid_in_avg row to", p)
print("Done 4b part 2.")