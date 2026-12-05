p = "backend/agents/calculation.py"
s = open(p, encoding="utf-8").read()
if "\nimport re\n" not in s:
    s = s.replace("import json\n", "import json\nimport re\n", 1)
a = s.index("def _single(rows):")
b = s.index("def _factor(fid):")
NEW = '''EST = re.compile(r"estimat|draft|provisional|projected|forecast", re.I)


def _is_est(r):
    return bool(EST.search((r["label"] or "") + " " + (r["cell"] or "")))


def _single(rows):
    if not rows:
        return None, "no evidence found"
    actual = [r for r in rows if not _is_est(r)]
    est = [r for r in rows if _is_est(r)]
    if not actual:
        return None, "only estimated values found; actual figure requested"
    vals = [r["value"] for r in actual]
    lo, hi = min(vals), max(vals)
    if hi - lo > 0.005 * max(abs(hi), abs(lo), 1e-9):
        return None, "conflicting actual values, no value selected: " + ", ".join(
            "%s (%s)" % (r["value"], r["filename"]) for r in actual)
    chosen = dict(actual[0])
    chosen["_notes"] = [
        "estimated value %s (%s %s) excluded from the calculation and flagged for review; "
        "actual value %s used" % (e["value"], e["filename"], e["cell"] or ("p%s" % e["page"]), chosen["value"])
        for e in est
        if abs(e["value"] - chosen["value"]) > 0.005 * max(abs(e["value"]), abs(chosen["value"]), 1e-9)]
    return chosen, None


'''
s = s[:a] + NEW + s[b:]
old = '"formula": "Scope1 + Scope2 (reported values)", "evidence_ids": ids})'
assert old in s, "append line not found"
s = s.replace(old, '"formula": "Scope1 + Scope2 (reported values)", "evidence_ids": ids,\n'
              '                        "notes": S1.get("_notes", []) + S2.get("_notes", [])})', 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)