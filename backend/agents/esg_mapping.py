import json
import os
import time
from typing import Optional

from pydantic import BaseModel

from backend import llm
from backend.db import database as db
from backend.extraction.engine import _year
from .base import BaseAgent, audit
from .rag import search, _tok
from .registry import register

SYSTEM = (
    "You map ESG questionnaire questions to extracted evidence rows. "
    "Choose exactly one evidence id from the candidate list that directly answers the question "
    "for the requested financial year, matching the metric, scope and unit. "
    "If no candidate directly answers it, return null. Never invent ids or numbers. "
    'Reply with JSON only: {"evidence_id": <integer or null>, "confidence": <0 to 1>, '
    '"reasoning": "<one short sentence>"}'
)


def load_questionnaire(path):
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True)
    out = []
    for ws in wb.worksheets:
        if ws.sheet_state != "visible":
            continue
        rows = list(ws.iter_rows())
        ncols = max((len(r) for r in rows), default=0)
        best, best_avg = None, 0
        for ci in range(ncols):
            lens = [len(r[ci].value) for r in rows[1:]
                    if ci < len(r) and isinstance(r[ci].value, str)]
            if lens and sum(lens) / len(lens) > best_avg:
                best, best_avg = ci, sum(lens) / len(lens)
        if best is None or best_avg < 20:
            continue
        for r in rows[1:]:
            v = r[best].value if best < len(r) else None
            if isinstance(v, str) and len(v.strip()) >= 12:
                out.append((ws.title, r[best].row, v.strip()))
    return out


def _jacc(a, b):
    A, B = set(_tok(a)), set(_tok(b))
    return len(A & B) / max(1, len(A | B))


def _fmt(v):
    return ("%.2f" % v).rstrip("0").rstrip(".")


class MapIn(BaseModel):
    questionnaire_path: str
    fy: Optional[str] = None
    limit: Optional[int] = None
    k: int = 8
    company: Optional[str] = None


class MapOut(BaseModel):
    questions: int = 0
    answered: int = 0
    conflict: int = 0
    not_found: int = 0
    llm_errors: int = 0


@register
class EsgMappingAgent(BaseAgent):
    name = "esg_mapping"
    description = "Maps questionnaire questions to evidence semantically with source references"
    tools = ["llm", "retrieval"]
    input_model = MapIn
    output_model = MapOut
    max_retries = 1

    def execute(self, data, run_id):
        name = os.path.basename(data.questionnaire_path)
        qs = load_questionnaire(data.questionnaire_path)
        if os.getenv("MAP_GT_ONLY") == "1":
            import csv

            def _fy(v):
                v = v.strip()
                return v if v.upper().startswith("FY") else "FY" + v
            who = (os.getenv("MAP_COMPANY") or "wipro").lower()
            key = {(r["sheet"], int(r["excel_row"])): r for r in csv.DictReader(
                open("data/questionnaire/questions_key.csv", encoding="utf-8-sig"))}
            gt = {(g["metric_key"].strip(), _fy(g["fy"])) for g in csv.DictReader(
                open("data/ground_truth/ground_truth.csv", encoding="utf-8-sig"))
                if (g.get("company") or "").strip().lower() == who}
            qs = [q for q in qs if key.get((q[0], q[1])) and
                  (key[(q[0], q[1])]["metric_key"].strip(), _fy(key[(q[0], q[1])]["fy"])) in gt]
        if data.limit:
            qs = qs[:data.limit]
        db.execute("DELETE FROM answers WHERE question_id IN "
                   "(SELECT id FROM questions WHERE questionnaire=?)", (name,))
        db.execute("DELETE FROM questions WHERE questionnaire=?", (name,))
        res = {"questions": 0, "answered": 0, "conflict": 0, "not_found": 0, "llm_errors": 0}

        for sheet, row, text in qs:
            y = _year(text)
            fy = y if (y and y.startswith("FY")) else data.fy
            qid = db.execute(
                "INSERT INTO questions(questionnaire, sheet, row_ref, text, fy_hint) VALUES (?,?,?,?,?)",
                (name, sheet, row, text, fy))
            res["questions"] += 1
            cands = search(text, fy=fy, k=data.k, company=data.company or os.getenv("MAP_COMPANY") or None)

            status, value, unit, ev_ids, conf, why = "not_found", None, None, [], 0.0, "no candidate evidence"
            if cands:
                lines = []
                for c in cands:
                    loc = ("p%s" % c["page"]) if c["page"] else (c["cell"] or "")
                    lines.append("[%d] %s | %s %s | %s | %s %s | key=%s" % (
                        c["id"], (c["label"] or "")[:120], _fmt(c["value"]), c["unit"] or "",
                        c["fy"] or "FY?", c["filename"], loc, c["metric_key"] or "-"))
                user = "Question: %s\nRequested year: %s\nCandidates:\n%s" % (
                    text, fy or "unspecified", "\n".join(lines))
                try:
                    raw = llm.chat([{"role": "system", "content": SYSTEM},
                                    {"role": "user", "content": user}],
                                   run_id=run_id, json_mode=True, model=os.getenv("MAP_MODEL") or None)
                    try:
                        js = json.loads(raw)
                    except Exception:
                        js = {}
                    try:
                        eid = int(js.get("evidence_id"))
                    except Exception:
                        eid = None
                    valid = {c["id"]: c for c in cands}
                    chosen = valid.get(eid)
                    if chosen is None:
                        why = js.get("reasoning") or "model found no direct match"
                    else:
                        conf = float(js.get("confidence") or 0)
                        why = js.get("reasoning") or ""
                        ev_ids = [chosen["id"]]
                        clash = []
                        if chosen["metric_key"]:
                            for c in cands:
                                if (c["id"] != chosen["id"] and c["metric_key"] == chosen["metric_key"]
                                        and c["fy"] == chosen["fy"]
                                        and c["document_id"] != chosen["document_id"]
                                        and c["unit"] == chosen["unit"]
                                        and _jacc(c["label"], chosen["label"]) >= 0.6):
                                    a, b = c["value"], chosen["value"]
                                    if abs(a - b) / max(abs(a), abs(b), 1e-9) > 0.01:
                                        clash.append(c)
                        if clash:
                            status = "conflict"
                            ev_ids = [chosen["id"]] + [c["id"] for c in clash]
                            vals = [{"evidence_id": c["id"], "value": c["value"], "unit": c["unit"],
                                     "source": c["filename"]} for c in [chosen] + clash]
                            db.execute(
                                "INSERT INTO conflicts(workflow_id, metric_key, fy, values_json, reason) "
                                "VALUES (?,?,?,?,?)",
                                (None, chosen["metric_key"], chosen["fy"], json.dumps(vals),
                                 "different values for the same metric and year across documents"))
                            why = "conflicting values across documents; needs review. " + why
                        else:
                            status, value, unit = "answered", chosen["value"], chosen["unit"]
                            if chosen["duplicate_copies"]:
                                why += " (%d duplicate copies not counted as independent confirmation)" % \
                                       chosen["duplicate_copies"]
                except Exception as e:
                    res["llm_errors"] += 1
                    why = "LLM error: %s" % str(e)[:200]
                time.sleep(float(os.getenv("MAP_SLEEP", "0.3")))

            db.execute(
                "INSERT INTO answers(workflow_id, question_id, status, answer_value, answer_unit, "
                "evidence_ids, confidence, reasoning, run_id) VALUES (?,?,?,?,?,?,?,?,?)",
                (None, qid, status, value, unit, json.dumps(ev_ids), conf, why, run_id))
            res[{"answered": "answered", "conflict": "conflict"}.get(status, "not_found")] += 1
        audit(None, self.name, "questionnaire_mapped", "questionnaire", None, dict(res, file=name))
        return res
