
import hashlib
import os
import re
from typing import List, Optional

from pydantic import BaseModel, Field

from backend.db import database as db
from backend.extraction.engine import extract
from .base import BaseAgent, audit
from .registry import register

KEY_RULES = [
    ("scope1", r"scope\s*1|direct\s+(ghg\s+)?emission"),
    ("scope2", r"scope\s*2|indirect\s+(ghg\s+)?emission"),
    ("scope3", r"scope\s*3"),
    ("energy_total", r"total\s+(energy|electricity)|energy\s+consum|electricity\s+consum"),
    ("energy_nonrenewable", r"non[- ]?renewable"),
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

    if "intensity" in l or "per rupee" in l:
        return "intensity"

    for key, pat in KEY_RULES:
        if re.search(pat, l):
            return key

    return None


def _page(loc):
    m = re.match(r"p(\d+)", loc or "")
    return int(m.group(1)) if m else None


def _cell(loc):
    return (
        loc
        if loc and ("!" in loc or loc.startswith(("table", "para")))
        else None
    )


def _sha(path):
    h = hashlib.sha256()

    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)

    return h.hexdigest()


def _document_sha(raw_sha, company, fy):
    company_key = re.sub(
        r"\s+", " ", (company or "__unassigned__").strip().lower()
    )
    fy_key = re.sub(
        r"\s+", " ", (fy or "unknown").strip().lower()
    )

    value = "%s|%s|%s" % (company_key, fy_key, raw_sha)

    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _chash(key, label, value, unit, fy):
    norm = re.sub(
        r"\W+", " ", (key or label or "").lower()
    ).strip()

    return hashlib.sha1(
        f"{norm}|{value}|{unit}|{fy}".encode()
    ).hexdigest()


class ExtractIn(BaseModel):
    paths: List[str]
    company: Optional[str] = None
    fy: Optional[str] = None
    source_type: str = "primary"
    source_url: Optional[str] = None


class ExtractOut(BaseModel):
    documents: List[dict] = Field(default_factory=list)
    total_metrics: int = 0
    keyed_metrics: int = 0
    hidden_sheet_metrics: int = 0
    duplicate_hashes: int = 0
    warnings: List[str] = Field(default_factory=list)


@register
class DocumentExtractionAgent(BaseAgent):
    name = "document_extraction"
    description = "Extracts normalized metrics from PDF, Excel, Word and scans"
    tools = ["pdfplumber", "openpyxl", "python-docx", "tesseract"]
    input_model = ExtractIn
    output_model = ExtractOut

    def execute(self, data, run_id):
        docs, warnings = [], []

        total = 0
        keyed = 0
        hidden = 0

        for path in data.paths:

            if not os.path.exists(path):
                warnings.append("missing file: %s" % path)
                continue

            raw_sha = _sha(path)

            sha = _document_sha(
                raw_sha,
                data.company,
                data.fy
            )

            ext = os.path.splitext(path)[1].lower().lstrip(".")
            filename = os.path.basename(path)

            existing = db.query(
                "SELECT id FROM documents WHERE sha256 = ?",
                (sha,)
            )

            if existing:

                doc_id = existing[0]["id"]

                db.execute(
                    "UPDATE documents SET filename=?, path=?, doc_type=?, "
                    "company=?, fy=?, source_type=?, source_url=?, "
                    "retrieved_at=datetime('now') WHERE id=?",
                    (
                        filename,
                        path,
                        ext,
                        data.company,
                        data.fy,
                        data.source_type,
                        data.source_url,
                        doc_id
                    )
                )

                db.execute(
                    "DELETE FROM evidence WHERE document_id=?",
                    (doc_id,)
                )

            else:

                doc_id = db.execute(
                    "INSERT INTO documents("
                    "filename, path, doc_type, company, fy, sha256, "
                    "source_type, source_url, retrieved_at"
                    ") VALUES (?,?,?,?,?,?,?,?,datetime('now'))",
                    (
                        filename,
                        path,
                        ext,
                        data.company,
                        data.fy,
                        sha,
                        data.source_type,
                        data.source_url
                    )
                )

            metrics = extract(path)

            if not metrics:
                warnings.append(
                    "%s: no metrics found (scan without OCR?)" % filename
                )

            rows = []

            for m in metrics:

                key = metric_key(m.label)
                fy = m.year or data.fy

                rows.append((
                    doc_id,
                    key,
                    m.label[:300],
                    m.value,
                    None,
                    m.unit,
                    fy,
                    m.facility,
                    None,
                    _page(m.location),
                    _cell(m.location),
                    m.confidence,
                    data.source_type,
                    "actual",
                    _chash(key, m.label, m.value, m.unit, fy),
                    (m.raw or "")[:500],
                    run_id
                ))

                keyed += 1 if key else 0
                hidden += 1 if m.hidden else 0

            conn = db.get_conn()

            try:
                conn.executemany(
                    "INSERT INTO evidence("
                    "document_id, metric_key, label, value, value_text, "
                    "unit, fy, facility, boundary, page, cell, confidence, "
                    "source_type, actual_or_estimated, content_hash, "
                    "snippet, run_id"
                    ") VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    rows
                )

                conn.commit()

            finally:
                conn.close()

            total += len(rows)

            docs.append({
                "document_id": doc_id,
                "filename": filename,
                "metrics": len(rows)
            })

            audit(
                None,
                self.name,
                "document_extracted",
                "document",
                doc_id,
                {
                    "file": filename,
                    "metrics": len(rows),
                    "company": data.company,
                    "fy": data.fy
                }
            )

        dup = db.query(
            "SELECT COUNT(*) c FROM ("
            "SELECT content_hash FROM evidence "
            "GROUP BY content_hash "
            "HAVING COUNT(DISTINCT document_id) > 1"
            ")"
        )[0]["c"]

        return {
            "documents": docs,
            "total_metrics": total,
            "keyed_metrics": keyed,
            "hidden_sheet_metrics": hidden,
            "duplicate_hashes": dup,
            "warnings": warnings
        }
