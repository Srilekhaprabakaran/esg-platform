import os

SCORING = r'''import argparse
import csv
import json
import os

from backend.db import database as db


def close(a, b):
    if a is None or b is None:
        return False
    return abs(a - b) <= max(0.01, 0.005 * max(abs(a), abs(b)))


def norm_fy(s):
    s = (s or "").strip()
    if not s:
        return None
    return s if s.upper().startswith("FY") else "FY" + s


def fnum(s):
    try:
        return float(str(s).replace(",", ""))
    except Exception:
        return None


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def pct(a, b):
    return round(100.0 * a / b, 1) if b else None


def score_extraction(gt):
    ev = {}
    for r in db.query("SELECT e.value, e.page, d.filename FROM evidence e "
                      "JOIN documents d ON d.id = e.document_id WHERE e.value IS NOT NULL"):
        ev.setdefault(r["filename"], []).append((r["value"], r["page"]))
    tot = found = page_ok = 0
    per_doc, misses, missing_docs = {}, [], set()
    for g in gt:
        v = fnum(g.get("value"))
        if v is None:
            continue
        doc = (g.get("document") or "").strip()
        tot += 1
        d = per_doc.setdefault(doc, {"total": 0, "found": 0, "page_ok": 0})
        d["total"] += 1
        rows = ev.get(doc)
        if rows is None:
            missing_docs.add(doc)
            continue
        hits = [x for x in rows if close(x[0], v)]
        if hits:
            found += 1
            d["found"] += 1
            pg = fnum(g.get("pdf_page"))
            if pg is None or any(x[1] == int(pg) for x in hits):
                page_ok += 1
                d["page_ok"] += 1
        else:
            misses.append("%s %s %s (%s p%s)" % (g["metric_key"], g["fy"], g["value"], doc, g.get("pdf_page")))
    return {"ground_truth_rows": tot, "value_found": found, "value_found_pct": pct(found, tot),
            "value_and_page_correct": page_ok, "value_and_page_pct": pct(page_ok, tot),
            "documents_not_ingested": sorted(missing_docs), "per_document": per_doc,
            "sample_misses": misses[:10]}


def get_ev(eid):
    r = db.query("SELECT e.id, e.value, e.fy, e.page, e.cell, d.filename FROM evidence e "
                 "JOIN documents d ON d.id = e.document_id WHERE e.id=?", (eid,))
    return dict(r[0]) if r else None


def score_autofill(key_rows, gt, company, questionnaire):
    key = {(r["sheet"], int(r["excel_row"])): r for r in key_rows}
    gt_idx = {}
    for g in gt:
        if company and (g.get("company") or "").strip().lower() != company.lower():
            continue
        gt_idx.setdefault((g["metric_key"].strip(), norm_fy(g["fy"])), []).append(g)
    rows = db.query("SELECT q.sheet, q.row_ref, a.status, a.answer_value, a.evidence_ids FROM answers a "
                    "JOIN questions q ON q.id = a.question_id WHERE q.questionnaire=?", (questionnaire,))
    n = answered = covered = vpass = 0
    gt_n = correct = ev_correct = 0
    no_gt = no_gt_answered = 0
    for r in rows:
        k = key.get((r["sheet"], r["row_ref"]))
        if not k:
            continue
        n += 1
        fy = norm_fy(k["fy"])
        evs = [e for e in (get_ev(i) for i in json.loads(r["evidence_ids"] or "[]")) if e]
        is_ans = r["status"] == "answered"
        if is_ans:
            answered += 1
            if evs and evs[0]["filename"] and (evs[0]["page"] or evs[0]["cell"]):
                covered += 1
            if evs and evs[0]["fy"] in (None, fy) and close(r["answer_value"], evs[0]["value"]):
                vpass += 1
        gts = gt_idx.get((k["metric_key"].strip(), fy))
        if not gts:
            no_gt += 1
            no_gt_answered += 1 if is_ans else 0
            continue
        gt_n += 1
        if is_ans and any(close(r["answer_value"], fnum(g["value"])) for g in gts):
            correct += 1
            for g in gts:
                pg = fnum(g.get("pdf_page"))
                if evs and evs[0]["filename"] == (g.get("document") or "").strip() and \
                        (pg is None or evs[0]["page"] == int(pg)):
                    ev_correct += 1
                    break
    return {"questions_with_answers": n, "answered": answered, "answered_pct": pct(answered, n),
            "questions_with_ground_truth": gt_n, "autofill_correct": correct,
            "autofill_accuracy_pct": pct(correct, gt_n),
            "evidence_matches_ground_truth": ev_correct, "evidence_match_pct": pct(ev_correct, gt_n),
            "evidence_coverage_pct": pct(covered, answered),
            "validation_pass_rate_pct": pct(vpass, answered),
            "questions_without_ground_truth": no_gt, "of_those_answered": no_gt_answered}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--company", default="Wipro")
    ap.add_argument("--questionnaire", default="esg_questionnaire.xlsx")
    ap.add_argument("--gt", default="data/ground_truth/ground_truth.csv")
    ap.add_argument("--key", default="data/questionnaire/questions_key.csv")
    a = ap.parse_args()
    gt = read_csv(a.gt)
    rep = {"extraction": score_extraction(gt),
           "autofill": score_autofill(read_csv(a.key), gt, a.company, a.questionnaire),
           "company": a.company}
    os.makedirs("docs", exist_ok=True)
    with open("docs/accuracy_scores.json", "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=2)
    print(json.dumps(rep, indent=2))
    print("\nSaved docs/accuracy_scores.json")
'''

os.makedirs("backend", exist_ok=True)
with open("backend/scoring.py", "w", encoding="utf-8", newline="\n") as f:
    f.write(SCORING)
print("wrote backend/scoring.py", len(SCORING), "bytes")

# speed options for the mapping agent: choose model and sleep via env vars
p = "backend/agents/esg_mapping.py"
s = open(p, encoding="utf-8").read()
a1 = "run_id=run_id, json_mode=True)"
b1 = 'run_id=run_id, json_mode=True, model=os.getenv("MAP_MODEL") or None)'
a2 = "time.sleep(1.0)"
b2 = 'time.sleep(float(os.getenv("MAP_SLEEP", "0.3")))'
if a1 in s:
    s = s.replace(a1, b1)
if a2 in s:
    s = s.replace(a2, b2)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p, "| MAP_MODEL" in s, 'MAP_MODEL' in s)
print("Done 4a.")