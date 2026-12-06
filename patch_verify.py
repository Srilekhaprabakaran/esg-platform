import re

p = "backend/agents/verification.py"
s = open(p, encoding="utf-8").read()
old_fn = '''def _similar(a, b):
    if len(a) < 2 or len(b) < 2:
        return False
    return len(a & b) / min(len(a), len(b)) >= 0.8
'''
new_fn = '''def _pair_ok(a, b):
    ta, tb = a["tok"], b["tok"]
    if len(ta) < 2 or len(tb) < 2:
        return False
    for r in (a, b):
        if re.search(r"\\d[\\d,.]*\\s*$", (r["label"] or "").strip()):
            return False
    if ("non" in ta) != ("non" in tb):
        return False
    if _est(a) or _est(b):
        return len(ta & tb) / min(len(ta), len(tb)) >= 0.8
    return len(ta & tb) / len(ta | tb) >= 0.7
'''
assert old_fn in s, "similar function not found"
s = s.replace(old_fn, new_fn, 1)
old_call = 'if not _similar(a["tok"], b["tok"]):'
assert old_call in s, "call not found"
s = s.replace(old_call, 'if not _pair_ok(a, b):', 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)