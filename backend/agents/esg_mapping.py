
import csv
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
    "Choose exactly one evidence id from the candidate list that directly "
    "answers the question for the requested financial year, matching the "
    "metric, scope and unit. If no candidate directly answers it, return null. "
    "Never invent ids or numbers. "
    'Reply with JSON only: {"evidence_id": <integer or null>, '
    '"confidence": <0 to 1>, "reasoning": "<one short sentence>"}'
)


def load_questionnaire(path):
    import openpyxl

    wb = openpyxl.load_workbook(path, data_only=True)
    out = []

    excluded_headers = {
        "information requested",
        "disclosure question",
        "question",
        "questions",
        "query",
        "reply",
        "response",
        "answer",
        "answers",
        "evidence",
    }

    try:
        for ws in wb.worksheets:
            if ws.sheet_state != "visible":
                continue

            rows = list(ws.iter_rows())
            ncols = max((len(r) for r in rows), default=0)

            best = None
            best_avg = 0

            for ci in range(ncols):
                lens = [
                    len(r[ci].value.strip())
                    for r in rows[1:]
                    if ci < len(r)
                    and isinstance(r[ci].value, str)
                    and r[ci].value.strip()
                ]

                if lens:
                    avg = sum(lens) / len(lens)
                    if avg > best_avg:
                        best = ci
                        best_avg = avg

            if best is None or best_avg < 20:
                continue

            for r in rows[1:]:
                v = r[best].value if best < len(r) else None

                if not isinstance(v, str):
                    continue

                text = v.strip()

                if len(text) < 12:
                    continue

                if text.casefold() in excluded_headers:
                    continue

                out.append((ws.title, r[best].row, text))

    finally:
        wb.close()

    return out

def _jacc(a, b):
    A = set(_tok(a or ""))
    B = set(_tok(b or ""))

    return len(A & B) / max(1, len(A | B))


def _fmt(v):
    if v is None:
        return "N/A"

    return ("%.2f" % float(v)).rstrip("0").rstrip(".")


def _normalize_company(value):
    return " ".join((value or "").strip().lower().split())


def _normalize_fy(value):
    value = (value or "").strip()

    if not value:
        return ""

    if value.upper().startswith("FY"):
        return value

    return "FY" + value


def _confidence(value):
    try:
        result = float(value or 0)
    except (TypeError, ValueError):
        return 0.0

    return max(0.0, min(1.0, result))


class MapIn(BaseModel):
    questionnaire_path: str
    fy: Optional[str] = None
    limit: Optional[int] = None
    k: int = 8
    company: Optional[str] = None
    workflow_id: Optional[int] = None


class MapOut(BaseModel):
    questions: int = 0
    answered: int = 0
    conflict: int = 0
    not_found: int = 0
    llm_errors: int = 0


@register
class EsgMappingAgent(BaseAgent):
    name = "esg_mapping"
    description = (
        "Maps questionnaire questions to company-specific ESG evidence "
        "with source references"
    )
    tools = ["llm", "retrieval"]
    input_model = MapIn
    output_model = MapOut
    max_retries = 1

    def execute(self, data, run_id):
        name = os.path.basename(data.questionnaire_path)

        company = (
            data.company
            or os.getenv("MAP_COMPANY")
            or ""
        ).strip()

        if not company:
            raise ValueError(
                "Company name is required for ESG questionnaire mapping."
            )

        company_key = _normalize_company(company)
        workflow_id = data.workflow_id

        if workflow_id is None:
            raise ValueError(
                "Workflow ID is required for ESG questionnaire mapping."
            )

        if not os.path.isfile(data.questionnaire_path):
            raise FileNotFoundError(
                "Questionnaire file not found: %s"
                % data.questionnaire_path
            )

        qs = load_questionnaire(data.questionnaire_path)

        # Optional ground-truth evaluation mode.
        if os.getenv("MAP_GT_ONLY") == "1":
            key_path = "data/questionnaire/questions_key.csv"
            gt_path = "data/ground_truth/ground_truth.csv"

            if not os.path.isfile(key_path):
                raise FileNotFoundError(key_path)

            if not os.path.isfile(gt_path):
                raise FileNotFoundError(gt_path)

            with open(
                key_path,
                newline="",
                encoding="utf-8-sig"
            ) as f:
                key_rows = list(csv.DictReader(f))

            with open(
                gt_path,
                newline="",
                encoding="utf-8-sig"
            ) as f:
                gt_rows = list(csv.DictReader(f))

            key = {}

            for r in key_rows:
                try:
                    key[(r["sheet"], int(r["excel_row"]))] = r
                except (KeyError, TypeError, ValueError):
                    continue

            gt = {
                (
                    (g.get("metric_key") or "").strip(),
                    _normalize_fy(g.get("fy"))
                )
                for g in gt_rows
                if _normalize_company(g.get("company")) == company_key
            }

            qs = [
                q for q in qs
                if key.get((q[0], q[1]))
                and (
                    (key[(q[0], q[1])].get("metric_key") or "").strip(),
                    _normalize_fy(key[(q[0], q[1])].get("fy"))
                ) in gt
            ]

        if data.limit is not None:
            if data.limit <= 0:
                raise ValueError("Question limit must be positive.")

            qs = qs[:data.limit]

        res = {
            "questions": 0,
            "answered": 0,
            "conflict": 0,
            "not_found": 0,
            "llm_errors": 0,
        }

        for sheet, row, text in qs:
            y = _year(text)
            fy = (
                y if y and y.startswith("FY")
                else data.fy
            )

            # Store each question with its company.
            qid = db.execute(
                "INSERT INTO questions "
                "(questionnaire, sheet, row_ref, text, fy_hint, company) "
                "VALUES (?,?,?,?,?,?)",
                (
                    name,
                    sheet,
                    row,
                    text,
                    fy,
                    company,
                )
            )

            res["questions"] += 1

            # Retrieval is restricted to the selected company.
            cands = search(
                text,
                fy=fy,
                k=data.k,
                company=company,
            )

            status = "not_found"
            value = None
            unit = None
            ev_ids = []
            conf = 0.0
            why = "no candidate evidence"

            if cands:
                lines = []

                for c in cands:
                    loc = (
                        "p%s" % c["page"]
                        if c.get("page")
                        else (c.get("cell") or "")
                    )

                    lines.append(
                        "[%d] %s | %s %s | %s | %s %s | key=%s"
                        % (
                            c["id"],
                            (c.get("label") or "")[:120],
                            _fmt(c.get("value")),
                            c.get("unit") or "",
                            c.get("fy") or "FY?",
                            c.get("filename") or "",
                            loc,
                            c.get("metric_key") or "-",
                        )
                    )

                user = (
                    "Company: %s\n"
                    "Question: %s\n"
                    "Requested year: %s\n"
                    "Candidates:\n%s"
                    % (
                        company,
                        text,
                        fy or "unspecified",
                        "\n".join(lines),
                    )
                )

                try:
                    raw = llm.chat(
                        [
                            {
                                "role": "system",
                                "content": SYSTEM,
                            },
                            {
                                "role": "user",
                                "content": user,
                            },
                        ],
                        run_id=run_id,
                        json_mode=True,
                        model=os.getenv("MAP_MODEL") or None,
                    )

                    try:
                        js = json.loads(raw)
                    except (TypeError, ValueError):
                        js = {}

                    try:
                        eid = int(js.get("evidence_id"))
                    except (TypeError, ValueError):
                        eid = None

                    valid = {
                        c["id"]: c
                        for c in cands
                    }

                    chosen = valid.get(eid)

                    if chosen is None:
                        why = (
                            js.get("reasoning")
                            or "model found no direct match"
                        )

                    else:
                        conf = _confidence(
                            js.get("confidence")
                        )

                        why = (
                            js.get("reasoning")
                            or "evidence selected by semantic mapping"
                        )

                        ev_ids = [chosen["id"]]
                        clash = []

                        if chosen.get("metric_key"):
                            for c in cands:
                                if (
                                    c["id"] != chosen["id"]
                                    and c.get("metric_key")
                                    == chosen.get("metric_key")
                                    and c.get("fy") == chosen.get("fy")
                                    and c.get("document_id")
                                    != chosen.get("document_id")
                                    and c.get("unit")
                                    == chosen.get("unit")
                                    and _jacc(
                                        c.get("label"),
                                        chosen.get("label"),
                                    ) >= 0.6
                                ):
                                    a = c.get("value")
                                    b = chosen.get("value")

                                    if a is None or b is None:
                                        continue

                                    difference = (
                                        abs(a - b)
                                        / max(abs(a), abs(b), 1e-9)
                                    )

                                    if difference > 0.01:
                                        clash.append(c)

                        if clash:
                            status = "conflict"

                            ev_ids = (
                                [chosen["id"]]
                                + [c["id"] for c in clash]
                            )

                            vals = [
                                {
                                    "evidence_id": c["id"],
                                    "value": c["value"],
                                    "unit": c.get("unit"),
                                    "source": c.get("filename"),
                                }
                                for c in [chosen] + clash
                            ]

                            # Store conflict under its company and workflow.
                            db.execute(
                                "INSERT INTO conflicts "
                                "(workflow_id, metric_key, fy, values_json, "
                                "reason, company) "
                                "VALUES (?,?,?,?,?,?)",
                                (
                                    workflow_id,
                                    chosen.get("metric_key"),
                                    chosen.get("fy"),
                                    json.dumps(vals),
                                    "Different values for the same metric "
                                    "and year across documents",
                                    company,
                                )
                            )

                            why = (
                                "Conflicting values across documents; "
                                "needs review. " + why
                            )

                        else:
                            status = "answered"
                            value = chosen["value"]
                            unit = chosen.get("unit")

                            duplicates = chosen.get(
                                "duplicate_copies", 0
                            )

                            if duplicates:
                                why += (
                                    " (%d duplicate copies not counted "
                                    "as independent confirmation)"
                                    % duplicates
                                )

                except Exception as e:
                    res["llm_errors"] += 1
                    why = "LLM error: %s" % str(e)[:200]

                time.sleep(
                    max(
                        0.0,
                        float(os.getenv("MAP_SLEEP", "0.3"))
                    )
                )

            # Keep previous workflow answers and approval history.
            # Each new workflow receives its own answer records.
            db.execute(
                "INSERT INTO answers "
                "(workflow_id, question_id, status, answer_value, "
                "answer_unit, evidence_ids, confidence, reasoning, run_id) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (
                    workflow_id,
                    qid,
                    status,
                    value,
                    unit,
                    json.dumps(ev_ids),
                    conf,
                    why,
                    run_id,
                )
            )

            if status == "answered":
                res["answered"] += 1
            elif status == "conflict":
                res["conflict"] += 1
            else:
                res["not_found"] += 1

        # Audit under the actual workflow.
        audit(
            workflow_id,
            self.name,
            "questionnaire_mapped",
            "questionnaire",
            None,
            dict(
                res,
                file=name,
                company=company,
            )
        )

        return res
