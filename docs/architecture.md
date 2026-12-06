# Architecture

```mermaid
flowchart TD
    U[User] --> D[Streamlit dashboard]
    D -->|HTTP| A[FastAPI server]
    A --> O[Orchestrator: workflow runner with saved state and resume]
    O --> P[Planner agent]
    P --> O
    O --> DE[Document Extraction agent<br/>PDF, Excel, Word, OCR]
    O --> WS[Web Search agent]
    WS --> WC[Web Scraping agent<br/>robots.txt, rate limits]
    O --> R[Research agent<br/>finds missing disclosures]
    O --> M[ESG Mapping agent]
    M <--> RAG[RAG agent<br/>BM25 + embeddings, year and company filters, duplicate detection]
    M --> L[Groq LLM<br/>picks evidence, never calculates]
    O --> C[Calculation agent<br/>Python, versioned emission factors]
    O --> V[Verification agent<br/>conflicts, actual vs estimated]
    O --> CO[Compliance agent<br/>missing disclosure vs non-compliance]
    O --> RG[Report Generation agent]
    DE --> DB[(SQLite)]
    WC --> DB
    RAG --> DB
    M --> DB
    C --> DB
    V --> DB
    CO --> DB
    O --> DB
    DB --> A
```

## Data flow

1. Documents are extracted into the `evidence` table: value, unit, year, page or cell, confidence, source type, content hash.
2. The Mapping agent retrieves candidate evidence for each question. The LLM chooses an evidence id, and Python copies the value from that row. The LLM never writes a number.
3. Calculation reads reported values and emission factors from the database. Estimates are excluded with a visible note.
4. Verification compares evidence across documents and escalates mismatches. Nothing is silently chosen.
5. Every agent run, LLM call, calculation, conflict, approval and workflow step is stored, so any answer can be traced back to its source.

## Database tables

`workflows`, `documents`, `evidence`, `questions`, `answers`, `agent_runs`, `llm_calls`, `calculations`, `conflicts`, `approvals`, `audit_log`, `emission_factors`, `unit_conversions`, `failure_injections`. Full schema: `backend/db/schema.sql`.