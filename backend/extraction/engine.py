import re, os
from dataclasses import dataclass, asdict
from typing import Optional

UNIT_RE = r"(kWh|MWh|GWh|GJ|TJ|tCO2e|tCO2|kgCO2e|kL|KL|m3|kg|tonnes?|MT|%|INR|crore|lakh|litres?)"
NUM_RE = r"-?\d[\d,]*\.?\d*"
YEAR_RE = re.compile(r"(?:FY\s?)?(20\d\d)(?:\s?[-–/]\s?(\d{2,4}))?")


@dataclass
class Metric:
    label: str
    value: Optional[float]
    unit: Optional[str]
    year: Optional[str]
    facility: Optional[str]
    source_file: str
    location: str
    confidence: float
    method: str
    hidden: bool = False
    raw: str = ""

    def dict(self):
        return asdict(self)


def _num(s):
    try:
        return float(s.replace(",", ""))
    except Exception:
        return None


def _year(text):
    m = YEAR_RE.search(text or "")
    if not m:
        return None
    return f"FY{m.group(1)}-{m.group(2)[-2:]}" if m.group(2) else m.group(1)


def _from_line(line, src, loc, method, conf, year_hint=None, facility=None):
    out = []
    m = re.match(rf"\s*(.{{4,120}}?)[\s:\-–|]+({NUM_RE})\s*{UNIT_RE}?\b", line)
    if m:
        v = _num(m.group(2))
        if v is not None:
            out.append(Metric(m.group(1).strip(), v, m.group(3), _year(line) or year_hint,
                              facility, src, loc, conf, method, raw=line.strip()))
    return out


def _ocr_page(path, idx):
    try:
        import fitz, pytesseract, io
        from PIL import Image
        pix = fitz.open(path)[idx].get_pixmap(dpi=200)
        return pytesseract.image_to_string(Image.open(io.BytesIO(pix.tobytes("png"))))
    except Exception:
        return ""


FY_HDR = re.compile(r"FY\s?(20\d\d)\s*[-–]\s*(\d{2,4})")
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


def extract_pdf(path, ocr_if_empty=True):
    import pdfplumber
    src = os.path.basename(path)
    res = []
    state = {"years": []}
    with pdfplumber.open(path) as pdf:
        for pno, page in enumerate(pdf.pages, 1):
            text = page.extract_text() or ""
            method, conf = "pdf_text", 0.7
            if len(text.strip()) < 30 and ocr_if_empty:
                text, method, conf = _ocr_page(path, pno - 1), "ocr", 0.5
            page_year = _year(text)
            for ti, table in enumerate(page.extract_tables() or [], 1):
                if not table or len(table) < 2:
                    continue
                header = [(c or "").strip() for c in table[0]]
                for ri, row in enumerate(table[1:], 1):
                    cells = [(c or "").strip() for c in row]
                    if not cells or not cells[0]:
                        continue
                    for ci, c in enumerate(cells[1:], 1):
                        mm = re.fullmatch(rf"({NUM_RE})\s*{UNIT_RE}?", c)
                        if mm and _num(mm.group(1)) is not None:
                            res.append(Metric(
                                cells[0], _num(mm.group(1)), mm.group(2),
                                _year(header[ci] if ci < len(header) else "") or page_year,
                                None, src, f"p{pno} table{ti} row{ri} col{ci}", 0.85,
                                "pdf_table", raw=" | ".join(cells)))
            for line in text.splitlines():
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


def extract_excel(path):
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


def extract_word(path):
    import docx
    src = os.path.basename(path)
    d = docx.Document(path)
    res = []
    for i, p in enumerate(d.paragraphs, 1):
        res += _from_line(p.text, src, f"para{i}", "word", 0.7)
    for ti, t in enumerate(d.tables, 1):
        header = [c.text.strip() for c in t.rows[0].cells] if t.rows else []
        for ri, row in enumerate(t.rows[1:], 1):
            cells = [c.text.strip() for c in row.cells]
            for ci, c in enumerate(cells[1:], 1):
                mm = re.fullmatch(rf"({NUM_RE})\s*{UNIT_RE}?", c)
                if mm and _num(mm.group(1)) is not None:
                    res.append(Metric(
                        cells[0], _num(mm.group(1)), mm.group(2),
                        _year(header[ci] if ci < len(header) else ""), None, src,
                        f"table{ti} row{ri} col{ci}", 0.85, "word", raw=" | ".join(cells)))
    return res


def extract(path):
    ext = os.path.splitext(path)[1].lower()
    return {".pdf": extract_pdf, ".xlsx": extract_excel, ".xlsm": extract_excel,
            ".docx": extract_word}[ext](path)


if __name__ == "__main__":
    import sys, json
    ms = extract(sys.argv[1])
    print(len(ms), "metrics")
    for m in ms[:15]:
        print(json.dumps(m.dict(), ensure_ascii=False))
