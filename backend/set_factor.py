import csv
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
