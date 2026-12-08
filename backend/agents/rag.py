

import os
import re
from typing import List, Optional

from pydantic import BaseModel, Field

from backend.db import database as db
from .base import BaseAgent
from .registry import register


_STATE = {
    "sig": None,
    "rows": [],
    "bm25": None,
    "emb": None,
    "model": None,
}


def _tok(s):
    return re.findall(r"[a-z0-9]+", (s or "").lower())


def _build():
    rows = [
        dict(r)
        for r in db.query(
            "SELECT e.id, e.document_id, e.metric_key, e.label, "
            "e.value, e.unit, e.fy, e.boundary, e.facility, "
            "e.page, e.cell, e.confidence, e.source_type, "
            "e.content_hash, e.snippet, "
            "d.filename, d.company "
            "FROM evidence e "
            "JOIN documents d ON d.id = e.document_id "
            "WHERE e.value IS NOT NULL "
            "ORDER BY e.id"
        )
    ]

    sig = tuple(
        (
            r["id"],
            r["company"],
            r["filename"],
            r["value"],
            r["unit"],
            r["fy"],
            r["boundary"],
            r["content_hash"],
        )
        for r in rows
    )

    if _STATE["sig"] == sig:
        return

    _STATE.update(
        sig=sig,
        rows=rows,
        bm25=None,
        emb=None,
    )

    if not rows:
        return

    texts = [
        " ".join(
            str(r.get(key) or "")
            for key in (
                "company",
                "label",
                "metric_key",
                "unit",
                "fy",
                "boundary",
                "facility",
                "filename",
                "snippet",
            )
        )
        for r in rows
    ]

    from rank_bm25 import BM25Okapi

    _STATE["bm25"] = BM25Okapi(
        [_tok(text) for text in texts]
    )

    if os.getenv("USE_EMBEDDINGS", "1") == "1":
        try:
            from sentence_transformers import SentenceTransformer

            if _STATE["model"] is None:
                _STATE["model"] = SentenceTransformer(
                    "BAAI/bge-small-en-v1.5"
                )

            _STATE["emb"] = _STATE["model"].encode(
                texts,
                normalize_embeddings=True,
            )

        except Exception as exc:
            _STATE["emb"] = None
            print(
                "[rag] Embeddings unavailable; using BM25:",
                exc,
            )


def search(
    query,
    fy=None,
    k=8,
    source_type=None,
    company=None,
    boundary=None,
):
    import numpy as np

    _build()
    rows = _STATE["rows"]

    if not rows or _STATE["bm25"] is None:
        return []

    bm = np.array(
        _STATE["bm25"].get_scores(_tok(query)),
        dtype=float,
    )

    if bm.size and bm.max() > 0:
        bm = bm / bm.max()

    score = bm

    if _STATE["emb"] is not None:
        qv = _STATE["model"].encode(
            [query],
            normalize_embeddings=True,
        )[0]

        sem = _STATE["emb"] @ qv

        sem = (sem - sem.min()) / (
            sem.max() - sem.min() + 1e-9
        )

        score = 0.5 * bm + 0.5 * sem

    order = np.argsort(-score)

    hits = []
    seen_hashes = {}

    for i in order:
        r = rows[int(i)]

        if company and (
            (r["company"] or "").strip().lower()
            != company.strip().lower()
        ):
            continue

        if fy and r["fy"] != fy:
            continue

        if source_type and r["source_type"] != source_type:
            continue

        if boundary and (
            (r["boundary"] or "").strip().lower()
            != boundary.strip().lower()
        ):
            continue

        content_hash = r["content_hash"]

        # Only deduplicate records with a real content hash.
        # NULL hashes must not merge unrelated evidence.
        if content_hash:
            if content_hash in seen_hashes:
                existing = seen_hashes[content_hash]
                existing["duplicate_copies"] += 1
                existing["duplicate_sources"].append(
                    r["filename"]
                )
                continue

        item = dict(
            r,
            score=round(float(score[int(i)]), 4),
            duplicate_copies=0,
            duplicate_sources=[],
        )

        if content_hash:
            seen_hashes[content_hash] = item

        hits.append(item)

        if len(hits) >= max(1, min(int(k), 100)):
            break

    return hits


class RagIn(BaseModel):
    query: str
    fy: Optional[str] = None
    k: int = Field(default=8, ge=1, le=100)
    company: Optional[str] = None
    source_type: Optional[str] = None
    boundary: Optional[str] = None


class RagOut(BaseModel):
    hits: List[dict] = Field(default_factory=list)


@register
class RagAgent(BaseAgent):
    name = "rag"
    description = (
        "Hybrid ESG evidence retrieval using BM25 and embeddings, "
        "with company, year, source and reporting-boundary filters."
    )
    tools = ["bm25", "embeddings"]
    input_model = RagIn
    output_model = RagOut

    def execute(self, data, run_id):
        return {
            "hits": search(
                data.query,
                fy=data.fy,
                k=data.k,
                company=data.company,
                source_type=data.source_type,
                boundary=data.boundary,
            )
        }
