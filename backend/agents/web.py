
import re
import time
from datetime import datetime, timezone
from typing import List, Optional
from urllib import robotparser
from urllib.parse import urljoin, urlparse

from pydantic import BaseModel

from backend.db import database as db
from backend.extraction.engine import _num, _year
from .base import BaseAgent, AgentError, audit
from .document_extraction import (
    metric_key,
    _chash,
    _document_sha,
)
from .registry import register

UA = "ESGPlatformBot/0.1 (student project; respects robots.txt)"
_LAST = {}
_ROBOTS = {}


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class SearchIn(BaseModel):
    query: str
    max_results: int = 5


class SearchOut(BaseModel):
    query: str = ""
    retrieved_at: str = ""
    results: List[dict] = []


@register
class WebSearchAgent(BaseAgent):
    name = "web_search"
    description = "Searches the web and records URL, title, snippet and retrieval timestamp"
    tools = ["ddgs"]
    input_model = SearchIn
    output_model = SearchOut

    def execute(self, data, run_id):
        try:
            try:
                from ddgs import DDGS
            except ImportError:
                from duckduckgo_search import DDGS

            hits = []
            errs = []

            for be in ("auto", "duckduckgo", "bing", "brave", "google"):
                try:
                    hits = list(
                        DDGS().text(
                            data.query,
                            max_results=data.max_results,
                            backend=be
                        )
                    )
                except Exception as e:
                    errs.append("%s: %s" % (be, str(e)[:60]))
                    continue

                if hits:
                    break

            if not hits:
                raise RuntimeError(
                    "; ".join(errs) or "no results from any backend"
                )

        except Exception as e:
            raise AgentError("web search failed: %s" % e)

        ts = _now()

        res = [
            {
                "url": h.get("href") or h.get("url"),
                "title": h.get("title"),
                "snippet": (h.get("body") or "")[:300],
                "retrieved_at": ts,
                "query": data.query
            }
            for h in hits
            if h.get("href") or h.get("url")
        ]

        return {
            "query": data.query,
            "retrieved_at": ts,
            "results": res
        }


def _robots(base, session):
    if base in _ROBOTS:
        return _ROBOTS[base]

    rp = robotparser.RobotFileParser()
    allow_all = False

    try:
        r = session.get(
            base + "/robots.txt",
            timeout=15,
            headers={"User-Agent": UA}
        )

        if r.status_code == 404:
            allow_all = True
        elif r.status_code >= 400:
            rp.parse(["User-agent: *", "Disallow: /"])
        else:
            rp.parse(r.text.splitlines())

    except Exception:
        rp.parse(["User-agent: *", "Disallow: /"])

    _ROBOTS[base] = (rp, allow_all)
    return _ROBOTS[base]


def _fetch(url, session, delay):
    p = urlparse(url)
    base = "%s://%s" % (p.scheme, p.netloc)

    rp, allow_all = _robots(base, session)

    if not (allow_all or rp.can_fetch(UA, url)):
        return None, "blocked by robots.txt"

    d = delay

    if not allow_all:
        d = max(delay, rp.crawl_delay(UA) or 0)

    wait = _LAST.get(p.netloc, 0) + d - time.time()

    if wait > 0:
        time.sleep(wait)

    r = session.get(
        url,
        timeout=30,
        headers={"User-Agent": UA}
    )

    _LAST[p.netloc] = time.time()

    if r.status_code >= 400:
        return None, "HTTP %d" % r.status_code

    if "html" not in r.headers.get("content-type", "").lower():
        return None, "not HTML (%s)" % r.headers.get("content-type", "")

    return r, None


def _tables(html, url):
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "html.parser")
    out = []

    for ti, t in enumerate(soup.find_all("table"), 1):

        rows = [
            [
                c.get_text(" ", strip=True)
                for c in tr.find_all(["th", "td"])
            ]
            for tr in t.find_all("tr")
        ]

        rows = [r for r in rows if r]

        if len(rows) < 2:
            continue

        header = rows[0]

        for ri, row in enumerate(rows[1:], 1):

            label = row[0]

            if len(re.findall(r"[A-Za-z]", label)) < 4:
                continue

            for ci, cell in enumerate(row[1:], 1):

                mm = re.fullmatch(
                    r"(-?\d[\d,]*\.?\d*)\s*(%|[A-Za-z]{1,12})?",
                    cell.strip()
                )

                if not mm:
                    continue

                v = _num(mm.group(1))

                if v is None:
                    continue

                hy = header[ci] if ci < len(header) else ""

                out.append({
                    "label": label,
                    "value": v,
                    "unit": mm.group(2),
                    "fy": _year(hy),
                    "loc": "table%d row%d col%d" % (ti, ri, ci),
                    "raw": " | ".join(row)
                })

    nxt = None

    a = soup.find("a", attrs={"rel": re.compile("next", re.I)})

    if a and a.get("href"):
        nxt = urljoin(url, a["href"])

    return out, nxt


class ScrapeIn(BaseModel):
    urls: List[str] = []
    company: Optional[str] = None
    fy: Optional[str] = None
    max_pages: int = 1
    delay_seconds: float = 2.0


class ScrapeOut(BaseModel):
    pages: List[dict] = []
    metrics: int = 0
    skipped: List[dict] = []


@register
class WebScrapingAgent(BaseAgent):
    name = "web_scraping"
    description = "Scrapes HTML tables respecting robots.txt and rate limits; records URL and retrieval time"
    tools = ["requests", "beautifulsoup4"]
    input_model = ScrapeIn
    output_model = ScrapeOut

    def execute(self, data, run_id):
        import hashlib
        import requests

        session = requests.Session()

        pages = []
        skipped = []
        total = 0

        for start in data.urls:

            url = start
            n = 0

            while url and n < data.max_pages:

                n += 1

                try:
                    r, why = _fetch(
                        url,
                        session,
                        data.delay_seconds
                    )

                except Exception as e:
                    skipped.append({
                        "url": url,
                        "reason": "fetch error: %s" % str(e)[:120]
                    })
                    break

                if r is None:
                    skipped.append({
                        "url": url,
                        "reason": why
                    })
                    break

                items, nxt = _tables(r.text, url)

                ts = _now()

                raw_sha = hashlib.sha256(r.content).hexdigest()

                sha = _document_sha(
                    raw_sha,
                    data.company,
                    data.fy
                )

                dom = re.sub(
                    r"\W+",
                    "_",
                    urlparse(url).netloc.replace("www.", "")
                )

                fname = "%s_web_%s_%s.html" % (
                    (data.company or "web").lower(),
                    dom,
                    sha[:6]
                )

                ex = db.query(
                    "SELECT id FROM documents WHERE sha256=?",
                    (sha,)
                )

                if ex:

                    doc_id = ex[0]["id"]

                    db.execute(
                        "UPDATE documents SET filename=?, path=?, doc_type=?, "
                        "company=?, fy=?, source_type=?, source_url=?, "
                        "retrieved_at=? WHERE id=?",
                        (
                            fname,
                            url,
                            "html",
                            data.company,
                            data.fy,
                            "secondary",
                            url,
                            ts,
                            doc_id
                        )
                    )

                    db.execute(
                        "DELETE FROM evidence WHERE document_id=?",
                        (doc_id,)
                    )

                else:

                    doc_id = db.execute(
                        "INSERT INTO documents("
                        "filename, path, doc_type, company, fy, sha256, "
                        "source_type, source_url, retrieved_at"
                        ") VALUES (?,?,?,?,?,?,?,?,?)",
                        (
                            fname,
                            url,
                            "html",
                            data.company,
                            data.fy,
                            sha,
                            "secondary",
                            url,
                            ts
                        )
                    )

                rows = []

                for it in items:

                    key = metric_key(it["label"])
                    fy = it["fy"] or data.fy

                    rows.append((
                        doc_id,
                        key,
                        it["label"][:300],
                        it["value"],
                        None,
                        it["unit"],
                        fy,
                        None,
                        None,
                        None,
                        it["loc"],
                        0.6,
                        "secondary",
                        "actual",
                        _chash(
                            key,
                            it["label"],
                            it["value"],
                            it["unit"],
                            fy
                        ),
                        it["raw"][:500],
                        run_id
                    ))

                if rows:

                    conn = db.get_conn()

                    try:
                        conn.executemany(
                            "INSERT INTO evidence("
                            "document_id, metric_key, label, value, value_text, "
                            "unit, fy, facility, boundary, page, cell, confidence, "
                            "source_type, actual_or_estimated, content_hash, "
                            "snippet, run_id"
                            ") VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                            rows
                        )

                        conn.commit()

                    finally:
                        conn.close()

                else:
                    skipped.append({
                        "url": url,
                        "reason": (
                            "no static tables found; the page may be "
                            "JavaScript-rendered (not supported)"
                        )
                    })

                total += len(rows)

                pages.append({
                    "url": url,
                    "document_id": doc_id,
                    "metrics": len(rows),
                    "retrieved_at": ts
                })

                audit(
                    None,
                    self.name,
                    "page_scraped",
                    "document",
                    doc_id,
                    {
                        "url": url,
                        "metrics": len(rows),
                        "company": data.company,
                        "fy": data.fy
                    }
                )

                url = nxt if n < data.max_pages else None

        return {
            "pages": pages,
            "metrics": total,
            "skipped": skipped
        }
