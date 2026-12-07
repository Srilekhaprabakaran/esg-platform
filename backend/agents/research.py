
import json
import re
from typing import List

from pydantic import BaseModel

from backend.db import database as db
from .base import BaseAgent
from .registry import register

CONFIG = "data/compliance/frameworks.json"


class ResIn(BaseModel):
    company: str
    fy: str


class ResOut(BaseModel):
    evidence_rows: int = 0
    gaps: List[dict] = []
    suggested_queries: List[str] = []


@register
class ResearchAgent(BaseAgent):
    name = "research"
    description = "Finds which required disclosures lack evidence and proposes external searches"
    tools = ["sqlite", "rules"]
    input_model = ResIn
    output_model = ResOut

    def execute(self, data, run_id):
        cfg = json.load(open(CONFIG, encoding="utf-8"))

        rows = [r["label"] or "" for r in db.query(
            "SELECT e.label FROM evidence e "
            "JOIN documents d ON d.id = e.document_id "
            "WHERE lower(trim(d.company)) = lower(trim(?)) "
            "AND e.fy = ? AND e.value IS NOT NULL",
            (data.company, data.fy)
        )]

        gaps, queries = [], []

        for req in cfg["requirements"]:
            if not req.get("applicable", True) or not req.get("material", True):
                continue

            if not any(
                re.search(p, lab.lower())
                for lab in rows
                for p in req["patterns"]
            ):
                gaps.append({
                    "id": req["id"],
                    "requirement": req["requirement"]
                })

                queries.append(
                    "%s %s %s sustainability report"
                    % (data.company, data.fy, req["requirement"])
                )

        return {
            "evidence_rows": len(rows),
            "gaps": gaps,
            "suggested_queries": queries
        }
