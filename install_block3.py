import os

FILES = {}

FILES["backend/agents/__init__.py"] = r'''from backend.agents import all_agents  # noqa: F401
from backend.agents import document_extraction  # noqa: F401
from backend.agents import rag  # noqa: F401
from backend.agents import esg_mapping  # noqa: F401
'''

FILES["backend/llm.py"] = r'''import os
import time

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

from backend.db import database as db

MODEL_BIG = os.getenv("GROQ_MODEL_BIG", "llama-3.3-70b-versatile")
MODEL_SMALL = os.getenv("GROQ_MODEL_SMALL", "llama-3.1-8b-instant")
# USD per 1M tokens (input, output). Check Groq's pricing page and update.
PRICE = {MODEL_BIG: (0.59, 0.79), MODEL_SMALL: (0.05, 0.08)}
_client = None


def client():
    global _client
    if _client is None:
        from groq import Groq
        key = os.environ.get("GROQ_API_KEY")
        if not key:
            raise RuntimeError("GROQ_API_KEY is not set in .env")
        _client = Groq(api_key=key)
    return _client


def chat(messages, run_id=None, model=None, json_mode=False, retries=3, temperature=0.0):
    model = model or MODEL_BIG
    last = None
    for attempt in range(1, retries + 1):
        t0 = time.time()
        try:
            kw = {"response_format": {"type": "json_object"}} if json_mode else {}
            r = client().chat.completions.create(
                model=model, messages=messages, temperature=temperature, **kw)
            u = r.usage
            pin, pout = PRICE.get(model, (0.0, 0.0))
            cost = (u.prompt_tokens * pin + u.completion_tokens * pout) / 1e6
            db.execute(
                "INSERT INTO llm_calls(run_id, model, prompt_tokens, completion_tokens, "
                "latency_ms, cost_usd, retries) VALUES (?,?,?,?,?,?,?)",
                (run_id, model, u.prompt_tokens, u.completion_tokens,
                 int((time.time() - t0) * 1000), cost, attempt - 1))
            return r.choices[0].message.content
        except Exception as e:
            last = e
            db.execute(
                "INSERT INTO llm_calls(run_id, model, latency_ms, retries, error) VALUES (?,?,?,?,?)",
                (run_id, model, int((time.time() - t0) * 1000), attempt, str(e)[:500]))
            time.sleep(2 * attempt)
    raise RuntimeError("LLM failed after %d attempts: %s" % (retries, last))
'''

FILES["backend/agents/rag.py"] = r'''import os
import re
from typing import List, Optional

from pydantic import BaseModel

from backend.db import database as db
from .base import BaseAgent
from .registry import register

_STATE = {"sig": None, "rows": [], "bm25": None, "emb": None, "model": None}


def _tok(s):
    return re.findall(r"[a-z0-9]+", (s or "").lower())


def _build():
    rows = [dict(r) for r in db.query(
        "SELECT e.id, e.document_id, e.metric_key, e.label, e.value, e.unit, e.fy, e.page, "
        "e.cell, e.confidence, e.source_type, e.content_hash, d.filename, d.company "
        "FROM evidence e JOIN documents d ON d.id = e.document_id WHERE e.value IS NOT NULL "
        "ORDER BY e.id")]
    sig = (len(rows), rows[-1]["id"] if rows else 0)
    if _STATE["sig"] == sig:
        return
    _STATE.update(sig=sig, rows=rows, bm25=None, emb=None)
    if not rows:
        return
    texts = ["%s %s %s %s" % (r["label"], r["metric_key"] or "", r["unit"] or "", r["fy"] or "")
             for r in rows]
    from rank_bm25 import BM25Okapi
    _STATE["bm25"] = BM25Okapi([_tok(t) for t in texts])
    if os.getenv("USE_EMBEDDINGS", "1") == "1":
        try:
            from sentence_transformers import SentenceTransformer
            if _STATE["model"] is None:
                _STATE["model"] = SentenceTransformer("BAAI/bge-small-en-v1.5")
            _STATE["emb"] = _STATE["model"].encode(texts, normalize_embeddings=True)
        except Exception as e:
            print("[rag] embeddings unavailable, using BM25 only:", e)


def search(query, fy=None, k=8, source_type=None):
    import numpy as np
    _build()
    rows = _STATE["rows"]
    if not rows:
        return []
    bm = np.array(_STATE["bm25"].get_scores(_tok(query)), dtype=float)
    if bm.max() > 0:
        bm = bm / bm.max()
    score = bm
    if _STATE["emb"] is not None:
        qv = _STATE["model"].encode([query], normalize_embeddings=True)[0]
        sem = _STATE["emb"] @ qv
        sem = (sem - sem.min()) / (sem.max() - sem.min() + 1e-9)
        score = 0.5 * bm + 0.5 * sem
    order = np.argsort(-score)[:400]
    hits, seen = [], {}
    for i in order:
        r = rows[i]
        if fy and r["fy"] not in (fy, None):
            continue
        if source_type and r["source_type"] != source_type:
            continue
        h = r["content_hash"]
        if h in seen:
            seen[h]["duplicate_copies"] += 1
            seen[h]["duplicate_sources"].append(r["filename"])
            continue
        item = dict(r, score=round(float(score[i]), 4), duplicate_copies=0, duplicate_sources=[])
        seen[h] = item
        hits.append(item)
    return hits[:k]


class RagIn(BaseModel):
    query: str
    fy: Optional[str] = None
    k: int = 8


class RagOut(BaseModel):
    hits: List[dict] = []


@register
class RagAgent(BaseAgent):
    name = "rag"
    description = "Hybrid retrieval (BM25 + embeddings) with year filter and duplicate detection"
    tools = ["bm25", "embeddings"]
    input_model = RagIn
    output_model = RagOut

    def execute(self, data, run_id):
        return {"hits": search(data.query, fy=data.fy, k=data.k)}
'''

for path, content in FILES.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("wrote", path, len(content), "bytes")
print("Done A.")