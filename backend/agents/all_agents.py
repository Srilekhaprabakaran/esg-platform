
from pydantic import BaseModel

from .base import BaseAgent
from .registry import register


class GenericIn(BaseModel):
    data: dict = {}


class GenericOut(BaseModel):
    data: dict = {}


class OrchestratorIn(BaseModel):
    objective: str
    steps: list[dict] = []


class OrchestratorOut(BaseModel):
    status: str
    planned_steps: int
    agents: list[str] = []


class OrchestratorAgent(BaseAgent):
    name = "orchestrator"
    description = "Coordinates ESG workflow planning, execution tracking and recovery"
    tools = ["workflow_engine", "audit", "retry", "resume"]
    input_model = OrchestratorIn
    output_model = OrchestratorOut

    def execute(self, data, run_id):
        agents = [
            step["agent"]
            for step in data.steps
            if isinstance(step, dict) and step.get("agent")
        ]

        return {
            "status": "ready",
            "planned_steps": len(agents),
            "agents": agents,
        }


SPECS = [
    ("planner", "Decides which steps and agents the objective needs", ["rules"]),
    ("research", "Decides what external evidence is still missing", ["llm"]),
    ("web_search", "Searches the web and records URL, date and timestamp", ["web_search"]),
    ("web_scraping", "Scrapes pages respecting robots.txt and rate limits", ["requests", "beautifulsoup4"]),
    ("document_extraction", "Extracts normalized metrics from PDF, Excel, Word and scans", ["pdfplumber", "openpyxl", "python-docx", "tesseract"]),
    ("esg_mapping", "Maps questionnaire questions to evidence semantically", ["llm", "retrieval"]),
    ("rag", "Hybrid retrieval with filters and duplicate detection", ["bm25", "embeddings"]),
    ("calculation", "Deterministic Scope 1, 2, 3 and intensity calculations", ["python"]),
    ("compliance", "Separates missing disclosure from non-compliance", ["rules"]),
    ("verification", "Detects conflicts and validates answers", ["python"]),
    ("report_generation", "Builds the final report with citations", ["llm"]),
]


def _todo(self, data, run_id):
    raise NotImplementedError(f"{self.name} is not implemented yet")


register(OrchestratorAgent)

for _name, _desc, _tools in SPECS:
    register(type(
        _name.title().replace("_", "") + "Agent",
        (BaseAgent,),
        {
            "name": _name,
            "description": _desc,
            "tools": _tools,
            "input_model": GenericIn,
            "output_model": GenericOut,
            "execute": _todo,
        },
    ))
