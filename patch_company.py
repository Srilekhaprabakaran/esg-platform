p = "backend/agents/rag.py"
s = open(p, encoding="utf-8").read()
reps = [
    ("def search(query, fy=None, k=8, source_type=None):",
     "def search(query, fy=None, k=8, source_type=None, company=None):"),
    ("order = np.argsort(-score)[:400]", "order = np.argsort(-score)[:1500]"),
    ('        r = rows[i]\n        if fy and',
     '        r = rows[i]\n        if company and not (r["filename"] or "").lower().startswith(company.lower()):\n            continue\n        if fy and'),
]
for a, b in reps:
    assert a in s, "not found: " + a[:40]
    s = s.replace(a, b)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)

p = "backend/agents/esg_mapping.py"
s = open(p, encoding="utf-8").read()
reps = [
    ("    limit: Optional[int] = None\n    k: int = 8\n",
     "    limit: Optional[int] = None\n    k: int = 8\n    company: Optional[str] = None\n"),
    ("cands = search(text, fy=fy, k=data.k)",
     'cands = search(text, fy=fy, k=data.k, company=data.company or os.getenv("MAP_COMPANY") or None)'),
]
for a, b in reps:
    assert a in s, "not found: " + a[:40]
    s = s.replace(a, b)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)