import os

FILES = {}

FILES["frontend/dashboard.py"] = r'''import os
import time

import altair as alt
import pandas as pd
import requests
import streamlit as st

API = os.getenv("API_URL", "http://127.0.0.1:8000")
st.set_page_config(page_title="ESG Intelligence Platform", layout="wide")


def call(method, path, **kw):
    try:
        r = requests.request(method, API + path, timeout=120, **kw)
        r.raise_for_status()
        return r.json()
    except Exception as e:  # noqa: BLE001
        st.error("API error %s %s: %s" % (method, path, e))
        return None


def loc(e):
    return ("p%s" % e["page"]) if e.get("page") else (e.get("cell") or "")


st.sidebar.title("ESG Intelligence")
health = call("GET", "/health")
if health:
    st.sidebar.success("API ok, %s agents" % health["agents"])
auto = st.sidebar.checkbox("Auto-refresh every 3 s")
wfs = call("GET", "/workflows") or []
sel = None
if wfs:
    sel = st.sidebar.selectbox(
        "Workflow", [w["id"] for w in wfs],
        format_func=lambda i: "#%s  %s" % (i, [w["status"] for w in wfs if w["id"] == i][0]))
if st.sidebar.button("Refresh now"):
    st.rerun()
agents = call("GET", "/agents") or []
t_run, t_live, t_q, t_mon, t_res, t_aud, t_acc = st.tabs(
    ["Run", "Live workflow", "Questionnaire", "Monitoring", "Results", "Audit and approvals", "Accuracy"])

with t_run:
    c1, c2 = st.columns(2)
    company = c1.text_input("Company (file name prefix)", "wipro")
    fy = c2.text_input("Financial year", "FY2024-25")
    q_up = st.file_uploader("Questionnaire (.xlsx)", type=["xlsx"])
    st.caption("Leave empty to use data/questionnaire/esg_questionnaire.xlsx")
    docs = st.file_uploader("New documents to extract (name must start with the company prefix)",
                            type=["pdf", "xlsx", "docx"], accept_multiple_files=True)
    limit = st.number_input("Limit questions (0 = all)", 0, 1000, 5)
    fail = st.selectbox("Inject a failure into an agent (recovery demo)",
                        ["none"] + [a["name"] for a in agents])
    if st.button("Run workflow", type="primary"):
        qpath = "data/questionnaire/esg_questionnaire.xlsx"
        if q_up:
            res = call("POST", "/upload", files={"file": (q_up.name, q_up.getvalue())})
            qpath = res["path"] if res else qpath
        paths = []
        for d in docs:
            res = call("POST", "/upload", files={"file": (d.name, d.getvalue())})
            if res:
                paths.append(res["path"])
        out = call("POST", "/workflows", json={
            "company": company, "fy": fy, "questionnaire": qpath, "paths": paths,
            "limit": int(limit) or None, "inject_failure": None if fail == "none" else fail})
        if out:
            st.success("Started workflow %s. Open the Live workflow tab." % out.get("workflow_id"))
            time.sleep(1)
            st.rerun()

with t_live:
    w = call("GET", "/workflows/%s" % sel) if sel else None
    if not w:
        st.info("No workflow yet. Start one in the Run tab.")
    else:
        a, b, c, d = st.columns(4)
        a.metric("Status", w["status"])
        b.metric("Steps done", "%d/%d" % (len(w["completed"]), len(w["plan"])))
        c.metric("LLM tokens", w["llm"]["prompt_tokens"] + w["llm"]["completion_tokens"])
        d.metric("LLM cost (USD)", round(w["llm"]["cost_usd"], 4))
        pend = next((s for s in w["plan"] if s not in w["completed"]), None)
        for s in w["plan"]:
            if s in w["completed"]:
                tag = "[done]"
            elif s == pend and w["status"] == "failed":
                tag = "[FAILED]"
            elif s == pend and w["status"] == "running":
                tag = "[running]"
            else:
                tag = "[waiting]"
            st.write("%s %s" % (tag, s))
        if w["status"] == "failed" and st.button("Resume from the failed step"):
            call("POST", "/workflows/%s/resume" % w["id"])
            time.sleep(1)
            st.rerun()
        runs = pd.DataFrame(w["runs"])
        if not runs.empty:
            st.subheader("Agent traces")
            st.dataframe(runs.drop(columns=["id"]))
            tl = runs.copy()
            tl["start"] = pd.to_datetime(tl["started_at"], errors="coerce")
            tl["end"] = pd.to_datetime(tl["ended_at"], errors="coerce").fillna(
                pd.Timestamp.now(tz="UTC"))
            st.subheader("Execution timeline")
            st.altair_chart(alt.Chart(tl).mark_bar().encode(
                x=alt.X("start:T", title="time"), x2="end:T",
                y=alt.Y("agent_name:N", sort=None, title=None), color="status:N",
                tooltip=["agent_name", "attempt", "status", "duration_ms"]), use_container_width=True)
            for _, r in runs[runs["status"] == "failed"].iterrows():
                with st.expander("Error: %s attempt %s" % (r["agent_name"], r["attempt"])):
                    st.code(r["error"] or "")
        if w["results"].get("report"):
            st.caption("Report written to " + w["results"]["report"])

with t_q:
    ans = call("GET", "/answers", limit=1000) or []
    if not ans:
        st.info("No answers yet.")
    else:
        df = pd.DataFrame([{
            "id": x["answer_id"], "question": x["question"], "status": x["status"],
            "answer": x["answer_value"], "unit": x["answer_unit"], "confidence": x["confidence"],
            "source": ("%s %s" % (x["evidence"][0]["filename"], loc(x["evidence"][0]))) if x["evidence"] else "",
            "review": x["approval"]["decision"] if x["approval"] else ""} for x in ans])
        sf = st.multiselect("Filter by status", sorted(df["status"].unique()), default=list(df["status"].unique()))
        st.dataframe(df[df["status"].isin(sf)], height=360)
        pick = st.selectbox("Review an answer", df["id"].tolist(),
                            format_func=lambda i: "%s: %s" % (i, df[df["id"] == i]["question"].iloc[0][:80]))
        x = next(a for a in ans if a["answer_id"] == pick)
        st.write("**%s**" % x["question"])
        st.write("Status: %s | Answer: %s %s | Confidence: %s" % (
            x["status"], x["answer_value"], x["answer_unit"] or "", x["confidence"]))
        st.write("Reasoning: " + (x["reasoning"] or ""))
        if x["evidence"]:
            st.dataframe(pd.DataFrame([{"file": e["filename"], "location": loc(e), "label": e["label"],
                                        "value": e["value"], "unit": e["unit"], "fy": e["fy"]}
                                       for e in x["evidence"]]))
        with st.form("approve_%s" % pick):
            who = st.text_input("Reviewer", "reviewer")
            dec = st.radio("Decision", ["approved", "rejected", "needs_evidence"], horizontal=True)
            cm = st.text_input("Comment")
            if st.form_submit_button("Submit review"):
                if call("POST", "/answers/%s/approval" % pick,
                        json={"reviewer": who, "decision": dec, "comment": cm}):
                    st.success("Saved to the approval and audit history.")

with t_mon:
    m = call("GET", "/monitoring")
    if m:
        l = m["llm"]
        cols = st.columns(6)
        for col, (k, v) in zip(cols, [("LLM calls", l["calls"]), ("Tokens in", l["prompt_tokens"]),
                                      ("Tokens out", l["completion_tokens"]),
                                      ("Cost USD", round(l["cost_usd"], 4)), ("LLM errors", l["errors"]),
                                      ("Avg latency ms", l["avg_latency_ms"])]):
            col.metric(k, v)
        st.subheader("Per agent")
        st.dataframe(pd.DataFrame(m["agents"]))
        st.subheader("Recent agent errors")
        st.dataframe(pd.DataFrame(m["agent_errors"]))
        st.subheader("Recent LLM errors")
        st.dataframe(pd.DataFrame(m["llm_errors"]))

with t_res:
    if w:
        r = w["results"]
        st.subheader("Calculations")
        for cc in r["calculation"]:
            st.write("**%s**: %s" % (cc["name"], cc.get("value", "blocked: " + str(cc.get("reason", "")))))
            st.json(cc, expanded=False)
        st.subheader("Conflicts escalated")
        for dd in r["conflicts"]:
            with st.expander(dd["reason"]):
                st.dataframe(pd.DataFrame(dd["values"]))
        st.subheader("Compliance")
        st.dataframe(pd.DataFrame(r["compliance"]))
    else:
        st.info("Select a workflow.")

with t_aud:
    st.subheader("Audit trail")
    st.dataframe(pd.DataFrame(call("GET", "/audit", limit=200, **({"workflow_id": sel} if sel else {})) or []))
    st.subheader("Approvals")
    st.dataframe(pd.DataFrame(call("GET", "/approvals") or []))

with t_acc:
    s = call("GET", "/scores")
    if s:
        e, f = s["extraction"], s["autofill"]
        cols = st.columns(4)
        cols[0].metric("Extraction (value found)", "%s%%" % e["value_found_pct"])
        cols[1].metric("Extraction (value and page)", "%s%%" % e["value_and_page_pct"])
        cols[2].metric("Auto-fill accuracy", "%s%%" % f["autofill_accuracy_pct"])
        cols[3].metric("Evidence coverage", "%s%%" % f["evidence_coverage_pct"])
        st.caption("Scored on %s questions with ground truth. Re-run python -m backend.scoring to refresh."
                   % f["questions_with_ground_truth"])
        st.json(s, expanded=False)

if auto:
    time.sleep(3)
    st.rerun()
'''

for path, content in FILES.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("wrote", path, len(content), "bytes")
print("Done 6b.")