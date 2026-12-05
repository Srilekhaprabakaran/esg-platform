import os

FILES = {}

FILES["backend/extraction/__init__.py"] = ""

FILES["backend/agents/__init__.py"] = r'''from backend.agents import all_agents  # noqa: F401
from backend.agents import document_extraction  # noqa: F401
'''

FILES["backend/check_extraction.py"] = r'''import sys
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
    print("\nSample evidence rows with a metric_key:")
    for r in db.query(
        "SELECT metric_key, label, value, unit, fy, page, cell, confidence FROM evidence "
        "WHERE metric_key IS NOT NULL ORDER BY confidence DESC LIMIT 15"
    ):
        print(dict(r))
'''

FILES["backend/extraction/engine.py"] = r'''import re, os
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


def extract_pdf(path, ocr_if_empty=True):
    import pdfplumber
    src = os.path.basename(path)
    res = []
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
                res += _from_line(line, src, f"p{pno}", method, conf, page_year)
    return res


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
        header = [str(merged.get((1, i + 1), c.value) or "") for i, c in enumerate(rows[0])]
        for r in rows[1:]:
            label = merged.get((r[0].row, 1), r[0].value)
            if not label or isinstance(label, (int, float)):
                continue
            for c in r[1:]:
                v = merged.get((c.row, c.column), c.value)
                if isinstance(v, (int, float)):
                    h = header[c.column - 1] if c.column - 1 < len(header) else ""
                    isf = str(wf.cell(c.row, c.column).value).startswith("=")
                    res.append(Metric(
                        str(label).strip(), float(v), None, _year(h), None, src,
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
'''

FILES["backend/agents/document_extraction.py"] = r'''import hashlib
import os
import re
from typing import List, Optional

from pydantic import BaseModel

from backend.db import database as db
from backend.extraction.engine import extract
from .base import BaseAgent, audit
from .registry import register

KEY_RULES = [
    ("scope1", r"scope\s*1|direct\s+(ghg\s+)?emission"),
    ("scope2", r"scope\s*2|indirect\s+(ghg\s+)?emission"),
    ("scope3", r"scope\s*3"),
    ("energy_total", r"total\s+(energy|electricity)|energy\s+consum|electricity\s+consum"),
    ("energy_renewable", r"renewable"),
    ("water_withdrawal", r"water\s+(withdraw|consum|drawn)"),
    ("water_discharge", r"water\s+discharg"),
    ("waste_total", r"total\s+waste|waste\s+generat"),
    ("waste_hazardous", r"hazardous"),
    ("employees_total", r"total\s+(number\s+of\s+)?employees|employees\s+\(a\)"),
    ("women_pct", r"women|female"),
    ("turnover", r"\bturnover\b|revenue"),
    ("injuries", r"ltifr|lost\s+time|fatalit|injur"),
]


def metric_key(label):
    l = (label or "").lower()
    for key, pat in KEY_RULES:
        if re.search(pat, l):
            return key
    return None


def _page(loc):
    m = re.match(r"p(\d+)", loc or "")
    return int(m.group(1)) if m else None


def _cell(loc):
    return loc if loc and ("!" in loc or loc.startswith(("table", "para"))) else None


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _chash(key, label, value, unit, fy):
    norm = re.sub(r"\W+", " ", (key or label or "").lower()).strip()
    return hashlib.sha1(f"{norm}|{value}|{unit}|{fy}".encode()).hexdigest()


class ExtractIn(BaseModel):
    paths: List[str]
    company: Optional[str] = None
    fy: Optional[str] = None
    source_type: str = "primary"
    source_url: Optional[str] = None


class ExtractOut(BaseModel):
    documents: List[dict] = []
    total_metrics: int = 0
    keyed_metrics: int = 0
    hidden_sheet_metrics: int = 0
    duplicate_hashes: int = 0
    warnings: List[str] = []


@register
class DocumentExtractionAgent(BaseAgent):
    name = "document_extraction"
    description = "Extracts normalized metrics from PDF, Excel, Word and scans"
    tools = ["pdfplumber", "openpyxl", "python-docx", "tesseract"]
    input_model = ExtractIn
    output_model = ExtractOut

    def execute(self, data, run_id):
        docs, warnings = [], []
        total = keyed = hidden = 0
        for path in data.paths:
            if not os.path.exists(path):
                warnings.append(f"missing file: {path}")
                continue
            sha = _sha(path)
            ext = os.path.splitext(path)[1].lower().lstrip(".")
            existing = db.query("SELECT id FROM documents WHERE sha256=?", (sha,))
            if existing:
                doc_id = existing[0]["id"]
                db.execute("DELETE FROM evidence WHERE document_id=?", (doc_id,))
            else:
                doc_id = db.execute(
                    "INSERT INTO documents(filename, path, doc_type, company, fy, sha256, "
                    "source_type, source_url, retrieved_at) VALUES (?,?,?,?,?,?,?,?,datetime('now'))",
                    (os.path.basename(path), path, ext, data.company, data.fy, sha,
                     data.source_type, data.source_url),
                )

            metrics = extract(path)
            if not metrics:
                warnings.append(f"{os.path.basename(path)}: no metrics found (scan without OCR?)")

            rows = []
            for m in metrics:
                key = metric_key(m.label)
                fy = m.year or data.fy
                rows.append((
                    doc_id, key, m.label[:300], m.value, None, m.unit, fy, m.facility, None,
                    _page(m.location), _cell(m.location), m.confidence, data.source_type,
                    "actual", _chash(key, m.label, m.value, m.unit, fy), (m.raw or "")[:500], run_id,
                ))
                keyed += 1 if key else 0
                hidden += 1 if m.hidden else 0
            conn = db.get_conn()
            try:
                conn.executemany(
                    "INSERT INTO evidence(document_id, metric_key, label, value, value_text, unit, fy, "
                    "facility, boundary, page, cell, confidence, source_type, actual_or_estimated, "
                    "content_hash, snippet, run_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    rows,
                )
                conn.commit()
            finally:
                conn.close()

            total += len(rows)
            docs.append({"document_id": doc_id, "filename": os.path.basename(path),
                         "metrics": len(rows)})
            audit(None, self.name, "document_extracted", "document", doc_id,
                  {"file": os.path.basename(path), "metrics": len(rows)})

        dup = db.query(
            "SELECT COUNT(*) c FROM (SELECT content_hash FROM evidence "
            "GROUP BY content_hash HAVING COUNT(DISTINCT document_id) > 1)"
        )[0]["c"]
        return {"documents": docs, "total_metrics": total, "keyed_metrics": keyed,
                "hidden_sheet_metrics": hidden, "duplicate_hashes": dup, "warnings": warnings}
'''

for path, content in FILES.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("wrote", path, len(content), "bytes")
print("Done. Now run: python -m backend.check_extraction data\\excel\\wipro_esg_workbook.xlsx")