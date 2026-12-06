p = "backend/agents/web.py"
s = open(p, encoding="utf-8").read()
old = "hits = list(DDGS().text(data.query, max_results=data.max_results))"
new = '''hits = []
            errs = []
            for be in ("auto", "duckduckgo", "bing", "brave", "google"):
                try:
                    hits = list(DDGS().text(data.query, max_results=data.max_results, backend=be))
                except Exception as e:  # noqa: BLE001
                    errs.append("%s: %s" % (be, str(e)[:60]))
                    continue
                if hits:
                    break
            if not hits:
                raise RuntimeError("; ".join(errs) or "no results from any backend")'''
assert old in s, "search line not found"
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)