

import os
import time

import altair as alt
import pandas as pd
import requests
import streamlit as st

API = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="ESG Intelligence Platform",
    layout="wide"
)


def call(method, path, **kw):
    try:
        response = requests.request(
            method,
            API + path,
            timeout=120,
            **kw
        )
        response.raise_for_status()
        return response.json()

    except Exception as e:
        st.error("API error %s %s: %s" % (method, path, e))
        return None


def loc(e):
    return (
        "p%s" % e["page"]
        if e.get("page")
        else (e.get("cell") or "")
    )


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("ESG Intelligence")

health = call("GET", "/health")

if health:
    st.sidebar.success(
        "API ok, %s agents" % health["agents"]
    )

auto = st.sidebar.checkbox("Auto-refresh every 3 s")

wfs = call("GET", "/workflows") or []

sel = None

if wfs:
    workflow_ids = [w["id"] for w in wfs]

    sel = st.sidebar.selectbox(
        "Workflow",
        workflow_ids,
        format_func=lambda i: "#%s  %s" % (
            i,
            next(
                (wf["status"] for wf in wfs if wf["id"] == i),
                "unknown"
            )
        )
    )

if st.sidebar.button("Refresh now"):
    st.rerun()


# Load selected workflow once.
w = call("GET", "/workflows/%s" % sel) if sel else None

agents = call("GET", "/agents") or []


# --------------------------------------------------
# TABS
# --------------------------------------------------

t_run, t_live, t_q, t_mon, t_res, t_aud, t_acc = st.tabs(
    [
        "Run",
        "Live workflow",
        "Questionnaire",
        "Monitoring",
        "Results",
        "Audit and approvals",
        "Accuracy"
    ]
)


# --------------------------------------------------
# RUN WORKFLOW
# --------------------------------------------------

with t_run:

    st.subheader("Start ESG workflow")

    c1, c2 = st.columns(2)

    company = c1.text_input(
        "Company name",
        placeholder="Enter any company name (e.g. Tata Steel)"
    ).strip()

    fy = c2.text_input(
        "Financial year",
        "FY2024-25"
    ).strip()

    q_up = st.file_uploader(
        "Questionnaire (.xlsx)",
        type=["xlsx"]
    )

    st.caption(
        "Leave empty to use data/questionnaire/esg_questionnaire.xlsx"
    )

    docs = st.file_uploader(
        "Upload company documents (PDF, XLSX or DOCX)",
        type=["pdf", "xlsx", "docx"],
        accept_multiple_files=True
    )

    st.caption(
        "Filenames can be anything. They do not need a company-name prefix."
    )

    limit = st.number_input(
        "Limit questions (0 = all)",
        min_value=0,
        max_value=1000,
        value=5
    )

    fail = st.selectbox(
        "Inject a failure into an agent (recovery demo)",
        ["none"] + [a["name"] for a in agents]
    )

    if st.button("Run workflow", type="primary"):

        if not company:
            st.error("Please enter a company name.")
            st.stop()

        if not fy:
            st.error("Please enter the financial year.")
            st.stop()

        qpath = "data/questionnaire/esg_questionnaire.xlsx"

        if q_up:

            upload_result = call(
                "POST",
                "/upload",
                files={
                    "file": (
                        q_up.name,
                        q_up.getvalue()
                    )
                }
            )

            if upload_result and upload_result.get("path"):
                qpath = upload_result["path"]
            else:
                st.error("Questionnaire upload failed.")
                st.stop()

        paths = []

        for document in docs:

            upload_result = call(
                "POST",
                "/upload",
                files={
                    "file": (
                        document.name,
                        document.getvalue()
                    )
                }
            )

            if upload_result and upload_result.get("path"):
                paths.append(upload_result["path"])
            else:
                st.error(
                    "Upload failed for %s" % document.name
                )
                st.stop()

        result = call(
            "POST",
            "/workflows",
            json={
                "company": company,
                "fy": fy,
                "questionnaire": qpath,
                "paths": paths,
                "limit": int(limit) or None,
                "inject_failure": (
                    None if fail == "none" else fail
                )
            }
        )

        if result:
            st.success(
                "Started workflow %s. Open the Live workflow tab."
                % result.get("workflow_id")
            )

            time.sleep(1)
            st.rerun()


# --------------------------------------------------
# LIVE WORKFLOW
# --------------------------------------------------

with t_live:

    if not w:
        st.info(
            "No workflow yet. Start one in the Run tab."
        )

    else:

        st.subheader("Workflow status")

        a, b, c, d = st.columns(4)

        a.metric("Status", w.get("status", "unknown"))

        b.metric(
            "Steps done",
            "%d/%d" % (
                len(w.get("completed", [])),
                len(w.get("plan", []))
            )
        )

        llm = w.get("llm", {})

        c.metric(
            "LLM tokens",
            llm.get("prompt_tokens", 0)
            + llm.get("completion_tokens", 0)
        )

        d.metric(
            "LLM cost (USD)",
            round(llm.get("cost_usd", 0), 4)
        )

        plan = w.get("plan", [])
        completed = w.get("completed", [])

        pending = next(
            (step for step in plan if step not in completed),
            None
        )

        st.subheader("Agent execution")

        for step in plan:

            if step in completed:
                tag = "[done]"

            elif step == pending and w.get("status") == "failed":
                tag = "[FAILED]"

            elif step == pending and w.get("status") == "running":
                tag = "[running]"

            else:
                tag = "[waiting]"

            st.write("%s %s" % (tag, step))

        if (
            w.get("status") == "failed"
            and st.button("Resume from the failed step")
        ):

            resume_result = call(
                "POST",
                "/workflows/%s/resume" % w["id"]
            )

            if resume_result:
                st.success("Workflow resume requested.")
                time.sleep(1)
                st.rerun()

        runs = pd.DataFrame(w.get("runs", []))

        if not runs.empty:

            st.subheader("Agent traces")

            st.dataframe(
                runs.drop(
                    columns=["id"],
                    errors="ignore"
                )
            )

            if "started_at" in runs.columns:

                timeline = runs.copy()

                timeline["start"] = pd.to_datetime(
                    timeline["started_at"],
                    errors="coerce",
                    utc=True
                )

                timeline["end"] = pd.to_datetime(
                    timeline["ended_at"],
                    errors="coerce",
                    utc=True
                ).fillna(pd.Timestamp.now(tz="UTC"))

                timeline = timeline.dropna(subset=["start"])

                if not timeline.empty:

                    st.subheader("Execution timeline")

                    chart = (
                        alt.Chart(timeline)
                        .mark_bar()
                        .encode(
                            x=alt.X(
                                "start:T",
                                title="Time"
                            ),
                            x2="end:T",
                            y=alt.Y(
                                "agent_name:N",
                                sort=None,
                                title=None
                            ),
                            color="status:N",
                            tooltip=[
                                "agent_name",
                                "attempt",
                                "status",
                                "duration_ms"
                            ]
                        )
                    )

                    st.altair_chart(
                        chart,
                        width="stretch"
                    )

            if "status" in runs.columns:

                failed_runs = runs[
                    runs["status"] == "failed"
                ]

                for _, run in failed_runs.iterrows():

                    with st.expander(
                        "Error: %s attempt %s"
                        % (
                            run.get("agent_name", "Unknown"),
                            run.get("attempt", "")
                        )
                    ):

                        st.code(
                            run.get("error") or ""
                        )

        report = w.get("results", {}).get("report")

        if report:
            st.caption("Report written to " + str(report))


# --------------------------------------------------
# QUESTIONNAIRE
# --------------------------------------------------

with t_q:

    st.subheader("Questionnaire answers")

    answers = call(
        "GET",
        "/answers",
        params={"limit": 1000}
    ) or []

    if not answers:

        st.info("No answers yet.")

    else:

        answer_rows = []

        for item in answers:

            evidence = item.get("evidence") or []
            approval = item.get("approval") or {}

            source = ""

            if evidence:
                source = "%s %s" % (
                    evidence[0].get("filename", ""),
                    loc(evidence[0])
                )

            answer_rows.append({
                "id": item.get("answer_id"),
                "question": item.get("question"),
                "status": item.get("status"),
                "answer": item.get("answer_value"),
                "unit": item.get("answer_unit"),
                "confidence": item.get("confidence"),
                "source": source,
                "review": approval.get("decision", "")
            })

        df = pd.DataFrame(answer_rows)

        if not df.empty:

            status_values = sorted(
                df["status"].dropna().unique().tolist()
            )

            selected_status = st.multiselect(
                "Filter by status",
                status_values,
                default=status_values
            )

            st.dataframe(
                df[df["status"].isin(selected_status)],
                height=360
            )

            answer_ids = df["id"].dropna().tolist()

            if answer_ids:

                selected_answer = st.selectbox(
                    "Review an answer",
                    answer_ids,
                    format_func=lambda i: "%s: %s" % (
                        i,
                        df[df["id"] == i]["question"].iloc[0][:80]
                    )
                )

                selected_item = next(
                    (
                        item for item in answers
                        if item.get("answer_id") == selected_answer
                    ),
                    None
                )

                if selected_item:

                    st.write(
                        "**%s**"
                        % selected_item.get("question", "")
                    )

                    st.write(
                        "Status: %s | Answer: %s %s | Confidence: %s"
                        % (
                            selected_item.get("status", ""),
                            selected_item.get("answer_value", ""),
                            selected_item.get("answer_unit") or "",
                            selected_item.get("confidence", "")
                        )
                    )

                    st.write(
                        "Reasoning: "
                        + str(selected_item.get("reasoning") or "")
                    )

                    evidence = selected_item.get("evidence") or []

                    if evidence:

                        evidence_rows = []

                        for ev in evidence:

                            evidence_rows.append({
                                "file": ev.get("filename", ""),
                                "location": loc(ev),
                                "label": ev.get("label", ""),
                                "value": ev.get("value", ""),
                                "unit": ev.get("unit", ""),
                                "fy": ev.get("fy", "")
                            })

                        st.dataframe(
                            pd.DataFrame(evidence_rows)
                        )

                    with st.form(
                        "approve_%s" % selected_answer
                    ):

                        reviewer = st.text_input(
                            "Reviewer",
                            "reviewer"
                        )

                        decision = st.radio(
                            "Decision",
                            [
                                "approved",
                                "rejected",
                                "needs_evidence"
                            ],
                            horizontal=True
                        )

                        comment = st.text_input("Comment")

                        if st.form_submit_button("Submit review"):

                            approval_result = call(
                                "POST",
                                "/answers/%s/approval"
                                % selected_answer,
                                json={
                                    "reviewer": reviewer,
                                    "decision": decision,
                                    "comment": comment
                                }
                            )

                            if approval_result:
                                st.success(
                                    "Saved to the approval and audit history."
                                )


# --------------------------------------------------
# MONITORING
# --------------------------------------------------

with t_mon:

    st.subheader("System monitoring")

    monitoring = call("GET", "/monitoring")

    if monitoring:

        llm = monitoring.get("llm", {})

        columns = st.columns(6)

        metrics = [
            ("LLM calls", llm.get("calls", 0)),
            ("Tokens in", llm.get("prompt_tokens", 0)),
            ("Tokens out", llm.get("completion_tokens", 0)),
            ("Cost USD", round(llm.get("cost_usd", 0), 4)),
            ("LLM errors", llm.get("errors", 0)),
            ("Avg latency ms", llm.get("avg_latency_ms", 0))
        ]

        for column, (label, value) in zip(columns, metrics):
            column.metric(label, value)

        st.subheader("Per agent")

        st.dataframe(
            pd.DataFrame(monitoring.get("agents", []))
        )

        st.subheader("Recent agent errors")

        st.dataframe(
            pd.DataFrame(monitoring.get("agent_errors", []))
        )

        st.subheader("Recent LLM errors")

        st.dataframe(
            pd.DataFrame(monitoring.get("llm_errors", []))
        )


# --------------------------------------------------
# RESULTS
# --------------------------------------------------

with t_res:

    if not w:

        st.info("Select a workflow.")

    else:

        results = w.get("results", {})

        st.subheader("Calculations")

        calculations = results.get("calculation", [])

        if isinstance(calculations, dict):
            calculations = [calculations]

        if calculations:

            for calculation in calculations:

                if not isinstance(calculation, dict):
                    calculation = {
                        "value": str(calculation)
                    }

                name = calculation.get(
                    "name",
                    calculation.get(
                        "metric",
                        "Calculation"
                    )
                )

                value = calculation.get(
                    "value",
                    "blocked: " + str(
                        calculation.get("reason", "")
                    )
                )

                st.write(
                    "**%s**: %s" % (name, value)
                )

                st.json(
                    calculation,
                    expanded=False
                )

        else:

            st.info(
                "No calculations available for this workflow."
            )

        st.subheader("Conflicts escalated")

        conflicts = results.get("conflicts", [])

        if isinstance(conflicts, dict):
            conflicts = [conflicts]

        if conflicts:

            for conflict in conflicts:

                if not isinstance(conflict, dict):
                    conflict = {
                        "reason": str(conflict),
                        "values": []
                    }

                with st.expander(
                    conflict.get("reason", "Conflict")
                ):

                    st.dataframe(
                        pd.DataFrame(
                            conflict.get("values", [])
                        )
                    )

        else:

            st.info("No conflicts escalated.")

        st.subheader("Compliance")

        compliance = results.get("compliance", [])

        if isinstance(compliance, dict):
            compliance = [compliance]

        st.dataframe(
            pd.DataFrame(compliance)
        )


# --------------------------------------------------
# AUDIT AND APPROVALS
# --------------------------------------------------

with t_aud:

    st.subheader("Audit trail")

    audit_query = {"limit": 200}

    if sel:
        audit_query["workflow_id"] = sel

    audit_data = call(
        "GET",
        "/audit",
        params=audit_query
    ) or []

    st.dataframe(
        pd.DataFrame(audit_data)
    )

    st.subheader("Approvals")

    approval_data = call(
        "GET",
        "/approvals"
    ) or []

    st.dataframe(
        pd.DataFrame(approval_data)
    )


# --------------------------------------------------
# ACCURACY
# --------------------------------------------------

with t_acc:

    st.subheader("Accuracy evaluation")

    scores = call("GET", "/scores")

    if scores:

        extraction = scores.get("extraction", {})
        autofill = scores.get("autofill", {})

        columns = st.columns(4)

        columns[0].metric(
            "Extraction (value found)",
            "%s%%" % extraction.get("value_found_pct", 0)
        )

        columns[1].metric(
            "Extraction (value and page)",
            "%s%%" % extraction.get("value_and_page_pct", 0)
        )

        columns[2].metric(
            "Auto-fill accuracy",
            "%s%%" % autofill.get("autofill_accuracy_pct", 0)
        )

        columns[3].metric(
            "Evidence coverage",
            "%s%%" % autofill.get("evidence_coverage_pct", 0)
        )

        st.caption(
            "Scored on %s questions with ground truth. "
            "Run python -m backend.scoring to refresh."
            % autofill.get("questions_with_ground_truth", 0)
        )

        st.json(
            scores,
            expanded=False
        )

    else:

        st.info(
            "No accuracy score report is available. "
            "Run python -m backend.scoring first."
        )


# --------------------------------------------------
# AUTO REFRESH
# --------------------------------------------------

if auto:

    time.sleep(3)
    st.rerun()
