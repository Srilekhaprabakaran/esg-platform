# ESG Intelligence Platform

An agent-based ESG platform for document extraction, evidence-based questionnaire auto-fill, ESG calculations, conflict detection, compliance verification, and report generation.

## Architecture
12 agents: Orchestrator, Planner, Research, Web Search, Web Scraping, Document Extraction, ESG Mapping, RAG, Calculation, Compliance, Verification, and Report Generation.

See `docs/architecture.md` and `backend/db/schema.sql`.

## Technology
FastAPI, Streamlit, SQLite, Groq, Python, BM25, sentence-transformers, Tesseract OCR.

## Setup
1. Create and activate a Python virtual environment.
2. Install dependencies using `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and configure your Groq API key.
4. Start the backend with `python -m uvicorn backend.server:app --port 8000`.
5. Start the dashboard with `streamlit run frontend/dashboard.py --server.port 8502`.

## Tests
Run `python -m pytest -q`. Previously recorded result: 14 passed.

## Evaluation
Extraction value found: 79.6%.
Extraction value and page correct: 75.7%.
Auto-fill accuracy: 100% on 4 ground-truth questions.
Evidence coverage: 100%.
Validation pass rate: 100%.

See `docs/accuracy_scores.json` and `docs/stress_test.json` for recorded evaluation results. Auto-fill accuracy uses a small test sample.

## Security
Never commit `.env`, API keys, or private documents.
