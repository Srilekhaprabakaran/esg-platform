
import os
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
        "SELECT e.id, e.document_id, e.metric_key, e.label, e.value, e.unit, "
        "e.fy, e.page, e.cell, e.confidence, e.source_type, e.content_hash, "
        "d.filename, d.company "
        "FROM evidence e "
        "JOIN documents d ON d.id = e.document_id "
        "WHERE e.value IS NOT NULL "
        "ORDER BY e.id"
    )]

    sig = tuple(
        (r["id"], r["company"], r["filename"])
        for r in rows
    )

    if _STATE["sig"] == sig:
        return

    _STATE.update(sig=sig, rows=rows, bm25=None, emb=None)

    if not rows:
        return

    texts = [
        "%s %s %s %s" % (
            r["label"],
            r["metric_key"] or "",
            r["unit"] or "",
            r["fy"] or ""
        )
        for r in rows
    ]

    from rank_bm25 import BM25Okapi
    _STATE["bm25"] = BM25Okapi([_tok(t) for t in texts])

    if os.getenv("USE_EMBEDDINGS", "1") == "1":
        try:
            from sentence_transformers import SentenceTransformer

            if _STATE["model"] is None:
                _STATE["model"] = SentenceTransformer(
                    "BAAI/bge-small-en-v1.5"
                )

            _STATE["emb"] = _STATE["model"].encode(
                texts,
                normalize_embeddings=True
            )

        except Exception as e:
            print("[rag] embeddings unavailable, using BM25 only:", e)


def search(query, fy=None, k=8, source_type=None, company=None):
    import numpy as np

    _build()
    rows = _STATE["rows"]

    if not rows:
        return []

    bm = np.array(
        _STATE["bm25"].get_scores(_tok(query)),
        dtype=float
    )

    if bm.max() > 0:
        bm = bm / bm.max()

    score = bm

    if _STATE["emb"] is not None:
        qv = _STATE["model"].encode(
            [query],
            normalize_embeddings=True
        )[0]

        sem = _STATE["emb"] @ qv
        sem = (sem - sem.min()) / (
            sem.max() - sem.min() + 1e-9
        )

        score = 0.5 * bm + 0.5 * sem

    order = np.argsort(-score)[:1500]
    hits, seen = [], {}

    for i in order:
        r = rows[i]

        if company and (
            (r["company"] or "").strip().lower()
            != company.strip().lower()
        ):
            continue

        if fy and r["fy"] not in (fy, None):
            continue

        if source_type and r["source_type"] != source_type:
            continue

        h = r["content_hash"]

        if h in seen:
            seen[h]["duplicate_copies"] += 1
            seen[h]["duplicate_sources"].append(r["filename"])
            continue

        item = dict(
            r,
            score=round(float(score[i]), 4),
            duplicate_copies=0,
            duplicate_sources=[]
        )

        seen[h] = item
        hits.append(item)

    return hits[:k]


class RagIn(BaseModel):
    query: str
    fy: Optional[str] = None
    k: int = 8
    company: Optional[str] = None


class RagOut(BaseModel):
    hits: List[dict] = []


@register
class RagAgent(BaseAgent):
    name = "rag"
    description = "Hybrid retrieval (BM25 + embeddings) with company/year filters and duplicate detection"
    tools = ["bm25", "embeddings"]
    input_model = RagIn
    output_model = RagOut

    def execute(self, data, run_id):
        return {
            "hits": search(
                data.query,
                fy=data.fy,
                k=data.k,
                company=data.company
            )
        }
