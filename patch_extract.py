p = "backend/extraction/engine.py"
s = open(p, encoding="utf-8").read()

HELPERS = r'''FY_HDR = re.compile(r"FY\s?(20\d\d)\s*[-–]\s*(\d{2,4})")
NUM_TOKEN = re.compile(r"^-?\(?\d[\d,]*\.?\d*\)?%?$")
PLACEHOLDERS = {"-", "–", "—", "N/A", "NA", "n/a", "Nil", "nil"}
UNIT_WORDS = re.compile(
    r"(Megajoule|Gigajoule|Joules?|GJ|kWh|MWh|kilolit(?:re|er)s?|KL|kL|metric tonnes?|tonnes?|"
    r"tCO\s?e|tCO2e|kgCO\s?e/\S+|%)\s*$", re.I)


def _hdr_years(line):
    return ["FY%s-%s" % (a, b[-2:]) for a, b in FY_HDR.findall(line)]


def _tok_val(t):
    t = t.strip()
    if t in PLACEHOLDERS:
        return "skip"
    if NUM_TOKEN.match(t):
        neg = t.startswith("(") and t.endswith(")")
        v = _num(t.strip("()%"))
        if v is None:
            return None
        return -v if neg else v
    return None


def _parse_row_line(line, src, loc, method, conf, years):
    if not years:
        return []
    toks = line.split()
    vals = []
    while toks and len(vals) < len(years):
        v = _tok_val(toks[-1])
        if v is None:
            break
        vals.append(v)
        toks.pop()
    vals.reverse()
    label = " ".join(toks).strip()
    if len(vals) != len(years) or len(re.findall(r"[A-Za-z]", label)) < 4:
        return []
    mu = UNIT_WORDS.search(label)
    unit = re.sub(r"\s+", "", mu.group(1)).replace("COe", "CO2e") if mu else None
    out = []
    for i, v in enumerate(vals):
        if v == "skip":
            continue
        out.append(Metric(label, float(v), unit, years[i], None, src, loc, conf, method,
                          raw=line.strip()))
    return out


'''

a = "def extract_pdf(path, ocr_if_empty=True):"
assert a in s, "extract_pdf not found"
s = s.replace(a, HELPERS + a, 1)

a = '    res = []\n    with pdfplumber.open(path) as pdf:'
assert a in s, "pdf loop start not found"
s = s.replace(a, '    res = []\n    state = {"years": []}\n    with pdfplumber.open(path) as pdf:', 1)

OLD = r'''            for line in text.splitlines():
                res += _from_line(line, src, f"p{pno}", method, conf, page_year)
    return res
'''
NEW = r'''            for line in text.splitlines():
                ys = _hdr_years(line)
                if len(ys) >= 2:
                    state["years"] = ys
                res += _parse_row_line(line, src, f"p{pno}", method, conf, state["years"])
    seen, out = set(), []
    for m in res:
        k = (m.location.split()[0], re.sub(r"\W+", " ", m.label.lower()).strip(), m.value, m.year)
        if k in seen:
            continue
        seen.add(k)
        out.append(m)
    return out
'''
assert OLD in s, "text-line loop not found"
s = s.replace(OLD, NEW, 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)

p = "backend/agents/document_extraction.py"
s = open(p, encoding="utf-8").read()
a = '    l = (label or "").lower()\n    for key, pat in KEY_RULES:'
assert a in s, "metric_key not found"
s = s.replace(a, '    l = (label or "").lower()\n    if "intensity" in l or "per rupee" in l:\n        return "intensity"\n    for key, pat in KEY_RULES:', 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)