NEW_EXCEL = '''def extract_excel(path):
    import openpyxl
    src = os.path.basename(path)
    res = []
    wb_v = openpyxl.load_workbook(path, data_only=True)
    wb_f = openpyxl.load_workbook(path, data_only=False)
    for ws in wb_v.worksheets:
        hidden = ws.sheet_state != "visible"
        wf = wb_f[ws.title]
        merged = {}
        for rng in ws.merged_cells.ranges:
            v = ws.cell(rng.min_row, rng.min_col).value
            for r in range(rng.min_row, rng.max_row + 1):
                for c in range(rng.min_col, rng.max_col + 1):
                    merged[(r, c)] = v
        rows = list(ws.iter_rows())
        if not rows:
            continue

        def val(c):
            return merged.get((c.row, c.column), c.value)

        hdr_idx = 0
        for i, r in enumerate(rows[:10]):
            n = sum(1 for c in r if isinstance(val(c), str) and _year(val(c)))
            if n >= 2:
                hdr_idx = i
                break
        header = [str(val(c) or "") for c in rows[hdr_idx]]
        unit_col = next((i for i, h in enumerate(header) if "unit" in h.lower()), None)

        for r in rows[hdr_idx + 1:]:
            label = val(r[0])
            if not label or isinstance(label, (int, float)):
                continue
            label = str(label).strip()
            unit = None
            if unit_col is not None and unit_col < len(r):
                u = val(r[unit_col])
                unit = str(u).strip() if u not in (None, "") else None
            if unit is None:
                mu = re.search(r"[(]([^)]{1,25})[)]", label)
                unit = mu.group(1).strip() if mu else None
            for c in r[1:]:
                if unit_col is not None and c.column - 1 == unit_col:
                    continue
                v = val(c)
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    h = header[c.column - 1] if c.column - 1 < len(header) else ""
                    isf = str(wf.cell(c.row, c.column).value).startswith("=")
                    res.append(Metric(
                        label, float(v), unit, _year(h), None, src,
                        f"{ws.title}!{c.coordinate}", 0.9 if not isf else 0.8, "excel",
                        hidden=hidden, raw=f"header={h}; formula={isf}"))
    return res


'''

p = "backend/extraction/engine.py"
s = open(p, encoding="utf-8").read()
a = s.index("def extract_excel")
b = s.index("def extract_word")
s = s[:a] + NEW_EXCEL + s[b:]
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)

p = "backend/agents/document_extraction.py"
s = open(p, encoding="utf-8").read()
if "energy_nonrenewable" not in s:
    old = '    ("energy_renewable", r"renewable"),'
    new = '    ("energy_nonrenewable", r"non[- ]?renewable"),\n' + old
    assert old in s, "renewable rule not found"
    s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)

CHECK = r"""import sys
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
"""
open("backend/check_extraction.py", "w", encoding="utf-8", newline="\n").write(CHECK)
print("wrote backend/check_extraction.py")