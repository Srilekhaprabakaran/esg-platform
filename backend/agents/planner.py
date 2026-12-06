from typing import List

from pydantic import BaseModel

from .base import BaseAgent
from .registry import register


class PlanIn(BaseModel):
    objective: str
    has_documents: bool = False
    has_questionnaire: bool = False
    has_web_query: bool = False
    has_web_urls: bool = False


class PlanOut(BaseModel):
    steps: List[dict] = []


@register
class PlannerAgent(BaseAgent):
    name = "planner"
    description = "Decides which steps and agents the objective needs (rule-based)"
    tools = ["rules"]
    input_model = PlanIn
    output_model = PlanOut

    def execute(self, data, run_id):
        s = []
        if data.has_documents:
            s.append({"agent": "document_extraction",
                      "reason": "new documents were supplied, so their metrics are extracted and normalized first"})
        if data.has_web_query:
            s.append({"agent": "web_search",
                      "reason": "search public sources for evidence the documents may lack"})
        if data.has_web_query or data.has_web_urls:
            s.append({"agent": "web_scraping",
                      "reason": "scrape the pages (robots.txt and rate limits respected) as secondary evidence"})
        s.append({"agent": "research",
                  "reason": "identify required disclosures that still lack evidence"})
        if data.has_questionnaire:
            s.append({"agent": "esg_mapping",
                      "reason": "a questionnaire was supplied, so each question is mapped to evidence with sources"})
        s.append({"agent": "calculation",
                  "reason": "deterministic emission totals and recomputation with versioned factors"})
        s.append({"agent": "verification",
                  "reason": "detect conflicting values (value, unit, actual vs estimated) and escalate"})
        s.append({"agent": "compliance",
                  "reason": "separate missing disclosures from non-compliance"})
        s.append({"agent": "report_generation",
                  "reason": "produce the report with source references for every figure"})
        return {"steps": s}
