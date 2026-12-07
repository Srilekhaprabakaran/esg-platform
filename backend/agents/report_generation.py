
import json
import os
from typing import List, Optional

from pydantic import BaseModel, Field

from backend.db import database as db
from .base import BaseAgent
from .registry import register


def _c(value):
    return str("" if value is None else value).replace("|", "/").replace("\n", " ")


def _num(value):
    if value is None:
        return "-"
    if value != 0 and abs(value) < 0.01:
        return repr(value)
    return ("{:,.4f}".format(value)).rstrip("0").rstrip(".")


def _src(evidence_id):
    rows = db.query(
        "SELECT d.filename, e.page, e.cell "
        "FROM evidence e JOIN documents d "
        "ON d.id = e.document_id WHERE e.id=?",
        (evidence_id,)
    )

    if not rows:
        return "missing evidence"

    row = rows[0]
    location = (
        "p%s" % row["page"]
        if row["page"]
        else (row["cell"] or "")
    )

    return "%s %s" % (row["filename"], location)


class RepIn(BaseModel):
    company: str
    fy: str
    questionnaire: Optional[str] = None
    workflow_id: int
    calc: List[dict] = Field(default_factory=list)
    conflicts: List[dict] = Field(default_factory=list)
    compliance: List[dict] = Field(default_factory=list)
    plan: List[dict] = Field(default_factory=list)


class RepOut(BaseModel):
    path: str = ""
    answers: int = 0


@register
class ReportGenerationAgent(BaseAgent):
    name = "report_generation"
    description = "Builds the final ESG report with source references"
    tools = ["python"]
    input_model = RepIn
    output_model = RepOut

    def execute(self, data, run_id):
        lines = [
            "# ESG report: %s, %s" % (data.company, data.fy),
            "",
            "_Calculations use Python and versioned emission factors._",
            "",
            "Workflow ID: %s" % data.workflow_id,
            "",
            "## Workflow plan",
            ""
        ]

        for step in data.plan:
            lines.append(
                "- **%s**: %s"
                % (step.get("agent"), step.get("reason", ""))
            )

        lines.extend(["", "## Calculations", ""])

        for calculation in data.calc:
            if calculation.get("status") == "ok":
                lines.append(
                    "- **%s**: %s %s. Formula: %s."
                    % (
                        calculation.get("name"),
                        _num(calculation.get("value")),
                        calculation.get("unit", ""),
                        calculation.get("formula", "")
                    )
                )

                if calculation.get("factor_id"):
                    lines.append(
                        "  - Emission factor: %s, version %s."
                        % (
                            calculation.get("factor_id"),
                            calculation.get("factor_version")
                        )
                    )

                if calculation.get("variance_pct") is not None:
                    lines.append(
                        "  - Reported Scope 2: %s (variance %s%%)."
                        % (
                            _num(calculation.get("reported_scope2")),
                            calculation.get("variance_pct")
                        )
                    )

                for note in calculation.get("notes", []):
                    lines.append("  - Note: %s" % note)

                if calculation.get("note"):
                    lines.append(
                        "  - Assumption: %s" % calculation["note"]
                    )
            else:
                lines.append(
                    "- **%s**: blocked. %s"
                    % (
                        calculation.get("name"),
                        calculation.get("reason")
                    )
                )

        lines.extend([
            "",
            "## Conflicts escalated for review",
            ""
        ])

        if not data.conflicts:
            lines.append("None found.")

        for conflict in data.conflicts:
            lines.append("- %s" % conflict.get("reason"))

            for value in conflict.get("values", []):
                lines.append(
                    "  - %s %s (%s) at %s, %s"
                    % (
                        _num(value.get("value")),
                        value.get("unit") or "",
                        value.get("type"),
                        value.get("source"),
                        value.get("location")
                    )
                )

        lines.extend([
            "",
            "## Compliance status",
            "",
            "| Requirement | Status |",
            "|---|---|"
        ])

        for finding in data.compliance:
            lines.append(
                "| %s | %s |"
                % (
                    _c(finding.get("requirement")),
                    _c(finding.get("status"))
                )
            )

        answer_count = 0

        if data.questionnaire:
            rows = db.query(
                "SELECT q.text, a.status, a.answer_value, "
                "a.answer_unit, a.confidence, a.evidence_ids "
                "FROM answers a "
                "JOIN questions q ON q.id = a.question_id "
                "WHERE q.questionnaire=? AND a.workflow_id=? "
                "ORDER BY q.id",
                (data.questionnaire, data.workflow_id)
            )

            answer_count = len(rows)
            status_counts = {}

            for row in rows:
                status = row["status"]
                status_counts[status] = (
                    status_counts.get(status, 0) + 1
                )

            lines.extend([
                "",
                "## Questionnaire answers (%d questions)" % answer_count,
                "",
                "Status counts: " + ", ".join(
                    "%s %d" % (key, value)
                    for key, value in sorted(status_counts.items())
                ),
                "",
                "| Question | Answer | Source | Confidence |",
                "|---|---|---|---|"
            ])

            for row in rows:
                evidence_ids = json.loads(
                    row["evidence_ids"] or "[]"
                )

                source = (
                    _src(evidence_ids[0])
                    if evidence_ids
                    else "-"
                )

                answer = (
                    "%s %s"
                    % (
                        _num(row["answer_value"]),
                        row["answer_unit"] or ""
                    )
                ).strip() if row["status"] == "answered" else row["status"]

                lines.append(
                    "| %s | %s | %s | %s |"
                    % (
                        _c(row["text"]),
                        _c(answer),
                        _c(source),
                        row["confidence"]
                    )
                )

        os.makedirs("docs/reports", exist_ok=True)

        safe_company = _c(data.company).replace("/", "_")
        safe_fy = _c(data.fy).replace("/", "_")

        path = (
            "docs/reports/%s_%s_workflow_%s_report.md"
            % (
                safe_company,
                safe_fy,
                data.workflow_id
            )
        )

        with open(path, "w", encoding="utf-8", newline="\n") as file:
            file.write("\n".join(lines) + "\n")

        return {
            "path": path,
            "answers": answer_count
        }
