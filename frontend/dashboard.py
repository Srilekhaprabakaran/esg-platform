import os
import html
import requests
import pandas as pd
import altair as alt
import streamlit as st

API = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(
    page_title="ESG Intelligence | Executive Analytics",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# API
# --------------------------------------------------

def call(method, path, **kwargs):
    try:
        response = requests.request(
            method,
            API + path,
            timeout=90,
            **kwargs
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        st.error("Backend connection error: %s" % exc)
        return None


def as_list(value):
    return value if isinstance(value, list) else []


def number(value, digits=1):
    try:
        return ("{:,.%df}" % digits).format(float(value))
    except (TypeError, ValueError):
        return "—"


def pct(value):
    return number(value, 1) + "%"


def safe(value):
    return html.escape(str(value if value is not None else "—"))


def card(label, value, detail, accent="green"):
    st.markdown(
        """
        <div class="metric-card">
          <div class="metric-label">{}</div>
          <div class="metric-value">{}</div>
          <div class="metric-detail">{}</div>
          <div class="metric-accent accent-{}"></div>
        </div>
        """.format(
            safe(label), safe(value), safe(detail), safe(accent)
        ),
        unsafe_allow_html=True
    )


def category_for(question):
    q = str(question).lower()

    if any(x in q for x in [
        "water", "energy", "emission", "carbon", "waste",
        "pollution", "environment", "renewable", "fuel"
    ]):
        return "Environmental"

    if any(x in q for x in [
        "employee", "women", "gender", "safety", "training",
        "human rights", "differently abled", "community",
        "social", "worker"
    ]):
        return "Social"

    if any(x in q for x in [
        "governance", "board", "director", "ethics",
        "corruption", "complaint", "audit", "accounts payable"
    ]):
        return "Governance"

    return "Other"


def make_chart(data, mark="bar", x=None, y=None, color=None):
    chart = alt.Chart(pd.DataFrame(data))

    if mark == "arc":
        return chart.mark_arc(innerRadius=65).encode(
            theta=alt.Theta("Count:Q"),
            color=alt.Color(
                "Status:N",
                scale=alt.Scale(
                    domain=["Answered", "Partially answered",
                            "Not found", "Other"],
                    range=["#10b981", "#f59e0b", "#ef4444", "#64748b"]
                ),
                legend=alt.Legend(orient="bottom")
            ),
            tooltip=["Status:N", "Count:Q"]
        ).properties(height=280)

    return chart.mark_bar(
        cornerRadiusTopLeft=5,
        cornerRadiusTopRight=5
    ).encode(
        x=alt.X(x, sort="-y", title=None),
        y=alt.Y(y, title=None),
        color=alt.Color(color, legend=None) if color else alt.value("#10b981"),
        tooltip="*"
    ).properties(height=300)


# --------------------------------------------------
# ADVANCED VISUAL DESIGN
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background: #08111f;
    color: #e5edf7;
}
[data-testid="stHeader"] {
    background: rgba(8,17,31,.95);
}
[data-testid="stSidebar"] {
    background: #101d2e;
    border-right: 1px solid #26364b;
}
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1600px;
}
h1, h2, h3 {
    color: #f1f5f9 !important;
}
.hero {
    background: linear-gradient(115deg,#102b35,#12243b 65%,#163b3b);
    border: 1px solid #28534f;
    border-radius: 20px;
    padding: 27px 30px;
    margin-bottom: 22px;
}
.hero-title {
    font-size: 29px;
    font-weight: 750;
    color: #f0fdf4;
}
.hero-sub {
    color: #a7c5c0;
    font-size: 14px;
    margin-top: 7px;
}
.metric-card {
    background: linear-gradient(145deg,#14243a,#101c2d);
    border: 1px solid #2b3d53;
    border-radius: 15px;
    padding: 19px;
    min-height: 132px;
    position: relative;
    overflow: hidden;
    margin-bottom: 10px;
}
.metric-label {
    color: #9fb1c6;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 1px;
}
.metric-value {
    color: #f8fafc;
    font-size: 29px;
    font-weight: 750;
    margin-top: 12px;
}
.metric-detail {
    color: #8fa5bb;
    font-size: 12px;
    margin-top: 5px;
}
.metric-accent {
    position: absolute;
    left: 0;
    bottom: 0;
    height: 3px;
    width: 100%;
}
.accent-green {background:#10b981}
.accent-blue {background:#38bdf8}
.accent-gold {background:#f59e0b}
.accent-red {background:#ef4444}
.section-label {
    color: #8ba5bd;
    text-transform: uppercase;
    font-size: 11px;
    letter-spacing: 1.5px;
    font-weight: 700;
    margin: 15px 0 10px 0;
}
.panel {
    background: #111f31;
    border: 1px solid #293b51;
    border-radius: 14px;
    padding: 17px;
}
div[data-testid="stMetric"] {
    background: #13243a;
    border: 1px solid #2b4059;
    padding: 15px;
    border-radius: 12px;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 1px solid #293b51;
}
.stTabs [data-baseweb="tab"] {
    background: #13243a;
    border-radius: 8px 8px 0 0;
    color: #b9c9d9;
    padding: 10px 17px;
}
.stTabs [aria-selected="true"] {
    background: #155e50 !important;
    color: white !important;
}
[data-testid="stDataFrame"] {
    border: 1px solid #293b51;
    border-radius: 10px;
}
div.stButton > button,
div.stDownloadButton > button {
    background: #087e68;
    color: white;
    border: 1px solid #159b7e;
    border-radius: 8px;
}
div.stButton > button:hover,
div.stDownloadButton > button:hover {
    background: #0b9a7d;
    color: white;
    border-color: #34d399;
}
/* DARK_READABILITY_PATCH */

/* Main text */
.stApp,
[data-testid="stAppViewContainer"] {
    background-color: #08111f !important;
    color: #f8fafc !important;
}

.stMarkdown, .stMarkdown p, .stMarkdown li,
.stMarkdown span, .stText, p, label,
[data-testid="stCaptionContainer"] {
    color: #e2eaf4 !important;
}

h1, h2, h3, h4, h5, h6,
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
    color: #ffffff !important;
    font-weight: 750 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #101d2e !important;
}
[data-testid="stSidebar"] * {
    color: #f1f5f9 !important;
}

/* Metric cards */
.metric-card {
    background: #14243a !important;
    border: 1px solid #3b526d !important;
}
.metric-label {
    color: #d3e2f2 !important;
    font-weight: 700 !important;
}
.metric-value {
    color: #ffffff !important;
    font-weight: 800 !important;
}
.metric-detail {
    color: #c0d0e0 !important;
}

/* Tabs */
.stTabs [data-baseweb="tab"] {
    background: #17283d !important;
    color: #f1f5f9 !important;
}
.stTabs [aria-selected="true"] {
    background: #087e68 !important;
    color: #ffffff !important;
}

/* Input fields */
.stTextInput input,
.stTextArea textarea,
[data-baseweb="select"] > div {
    background-color: #17283d !important;
    color: #ffffff !important;
    border-color: #526982 !important;
}
.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #b7c6d8 !important;
}

/* Buttons */
.stButton button,
.stDownloadButton button,
button[kind="primary"] {
    background: #087e68 !important;
    color: #ffffff !important;
    border: 1px solid #34d399 !important;
    font-weight: 700 !important;
}

/* Information panels */
[data-testid="stAlert"] {
    background: #17283d !important;
    color: #ffffff !important;
    border: 1px solid #526982 !important;
}

/* Tables and data areas */
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    border: 1px solid #3b526d !important;
    border-radius: 10px !important;
}

/* Select boxes and dropdowns */
[role="listbox"],
[role="option"] {
    background: #17283d !important;
    color: #ffffff !important;
}

/* Captions and secondary text */
small, .stCaption, [data-testid="stCaptionContainer"] p {
    color: #c3d2e2 !important;
}

/* Divider */
hr {
    border-color: #344960 !important;
}

/* PUBLIC_DARK_INPUT_THEME_PATCH */

/* Text inputs, question boxes and number fields */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input,
[data-baseweb="input"] input,
[data-baseweb="textarea"] textarea {
    background-color: #17283d !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #ffffff !important;
    border: 1px solid #526982 !important;
}

/* Dropdown controls */
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
    background-color: #17283d !important;
    color: #ffffff !important;
    border-color: #526982 !important;
}

/* Dropdown menus */
[data-baseweb="popover"],
[data-baseweb="menu"],
[role="listbox"],
[role="option"] {
    background-color: #17283d !important;
    color: #ffffff !important;
}

/* Answer and notification panels */
[data-testid="stAlert"],
.stAlert {
    background-color: #17283d !important;
    color: #ffffff !important;
    border: 1px solid #526982 !important;
}

[data-testid="stAlert"] *,
.stAlert * {
    color: #ffffff !important;
}

/* Form labels and placeholders */
[data-testid="stWidgetLabel"] *,
[data-testid="stTextInput"] label,
[data-testid="stTextArea"] label {
    color: #f1f5f9 !important;
}

[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {
    color: #b7c6d8 !important;
    -webkit-text-fill-color: #b7c6d8 !important;
}


/* ESG WIDGET CONTRAST FIX */
.stApp [data-baseweb="input"] input,
.stApp [data-baseweb="textarea"] textarea,
.stApp [data-testid="stTextInput"] input,
.stApp [data-testid="stTextArea"] textarea,
.stApp [data-testid="stNumberInput"] input {
    background-color: #24476b !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border: 1px solid #6b91b8 !important;
}

.stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div,
.stApp [data-testid="stMultiSelect"] [data-baseweb="select"] > div,
.stApp [data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #24476b !important;
    color: #ffffff !important;
    border-color: #6b91b8 !important;
}

.stApp [data-testid="stSelectbox"] *,
.stApp [data-testid="stSidebar"] [data-baseweb="select"] * {
    color: #ffffff !important;
}

.stApp [data-testid="stFileUploader"] section,
.stApp [data-testid="stFileUploader"] section > div {
    background-color: #193653 !important;
    color: #ffffff !important;
    border-color: #6b91b8 !important;
}

.stApp [data-testid="stAlert"],
.stApp [data-testid="stAlert"] > div,
.stApp .stAlert {
    background-color: #193653 !important;
    color: #ffffff !important;
    border-color: #6b91b8 !important;
}

.stApp [data-testid="stAlert"] p,
.stApp [data-testid="stAlert"] span {
    color: #ffffff !important;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# LOAD LIVE BACKEND DATA
# --------------------------------------------------

health = call("GET", "/health") or {}
workflows = as_list(call("GET", "/workflows", params={"limit": 50}))
monitoring = call("GET", "/monitoring") or {}
scores = call("GET", "/scores") or {}
approvals = as_list(call("GET", "/approvals", params={"limit": 200}))

st.sidebar.markdown("## 🌿 ESG Intelligence")
st.sidebar.caption("Executive analytics platform")
st.sidebar.divider()

workflow_options = ["Latest workflow"] + [
    w.get("id") for w in workflows if w.get("id") is not None
]

selected_workflow = st.sidebar.selectbox(
    "Workflow data",
    workflow_options,
    format_func=lambda x: (
        x if isinstance(x, str)
        else "Workflow #%s" % x
    )
)

answer_params = {"limit": 500}
audit_params = {"limit": 200}

if selected_workflow != "Latest workflow":
    answer_params["workflow_id"] = selected_workflow
    audit_params["workflow_id"] = selected_workflow

answers = as_list(
    call("GET", "/answers", params=answer_params)
)
audit = as_list(
    call("GET", "/audit", params=audit_params)
)

llm = monitoring.get("llm") or {}
agent_data = as_list(monitoring.get("agents"))
extraction = scores.get("extraction") or {}
autofill = scores.get("autofill") or {}

company = scores.get("company", "ESG Company")


# --------------------------------------------------
# PREPARE QUESTIONNAIRE AND EVIDENCE DATA
# --------------------------------------------------

status_counts = {
    "Answered": 0,
    "Partially answered": 0,
    "Not found": 0,
    "Other": 0
}

question_rows = []
evidence_rows = []
category_counts = {}

for answer in answers:
    status = str(answer.get("status") or "unknown").lower()

    if status == "answered":
        display_status = "Answered"
    elif status in ("partial", "partially_answered", "partially answered"):
        display_status = "Partially answered"
    elif status in ("not_found", "not found", "missing", "unanswered"):
        display_status = "Not found"
    else:
        display_status = "Other"

    status_counts[display_status] += 1

    question = answer.get("question") or "Unnamed question"
    category = category_for(question)
    category_counts.setdefault(
        category,
        {"total": 0, "answered": 0}
    )
    category_counts[category]["total"] += 1

    if display_status == "Answered":
        category_counts[category]["answered"] += 1

    evidence = answer.get("evidence") or []
    confidence = answer.get("confidence")

    question_rows.append({
        "Question ID": answer.get("answer_id"),
        "Category": category,
        "Question": question,
        "Status": display_status,
        "Answer": answer.get("answer_value"),
        "Unit": answer.get("answer_unit"),
        "Confidence": (
            round(float(confidence) * 100, 1)
            if confidence is not None else None
        ),
        "Evidence count": len(evidence)
    })

    for ev in evidence:
        evidence_rows.append({
            "Question": question,
            "Metric": ev.get("label"),
            "Value": ev.get("value"),
            "Unit": ev.get("unit"),
            "Financial year": ev.get("fy"),
            "Boundary": ev.get("boundary"),
            "Document": ev.get("filename"),
            "Page": ev.get("page"),
            "Evidence ID": ev.get("id")
        })

total_questions = len(answers)
answered_count = status_counts["Answered"]
completion = (
    answered_count / total_questions * 100
    if total_questions else 0
)

with_evidence = sum(
    1 for a in answers if a.get("evidence")
)
evidence_coverage = (
    with_evidence / total_questions * 100
    if total_questions else 0
)

# Use accuracy report metrics when available.
autofill_pct = autofill.get("autofill_accuracy_pct")
extraction_pct = extraction.get("value_found_pct")
page_pct = extraction.get("value_and_page_pct")


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div class="hero">
  <div class="hero-title">🌿 ESG Intelligence Dashboard</div>
  <div class="hero-sub">
    Executive overview · Sustainability performance ·
    Questionnaire intelligence · Evidence assurance
  </div>
</div>
""", unsafe_allow_html=True)

col1, col2, col3, col4, col5, col6 = st.columns(6)

with col1:
    card("ESG company", company, "Current score report", "green")
with col2:
    card("AI agents", health.get("agents", len(agent_data)), "Connected agents", "blue")
with col3:
    card("Questions", total_questions, "Selected workflow", "blue")
with col4:
    card("Completion", pct(completion), "% answered", "green")
with col5:
    card("Evidence coverage", pct(evidence_coverage), "Questions with evidence", "gold")
with col6:
    card(
        "Autofill accuracy",
        pct(autofill_pct) if autofill_pct is not None else "N/A",
        "Ground-truth evaluation",
        "green"
    )

st.caption(
    "Backend: %s · API status: %s · Database: %s"
    % (
        API,
        health.get("status", "unavailable"),
        health.get("database", "unknown")
    )
)

st.divider()


# --------------------------------------------------
# MAIN NAVIGATION
# --------------------------------------------------

tabs = st.tabs([
    "Executive Overview",
    "ESG Analytics",
    "Questionnaire Intelligence",
    "Evidence Explorer",
    "AI Operations",
    "Audit & Quality",
    "Ask ESG Intelligence",
    "Document Upload & Processing"
])


# --------------------------------------------------
# TAB 1: EXECUTIVE OVERVIEW
# --------------------------------------------------

with tabs[0]:
    st.subheader("Executive performance overview")
    st.caption("Live metrics calculated from the selected workflow and accuracy report.")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        card(
            "Questions answered",
            "%s / %s" % (answered_count, total_questions),
            "Questionnaire completion",
            "green"
        )
    with c2:
        card(
            "Evidence-backed answers",
            "%s / %s" % (with_evidence, total_questions),
            "Answers linked to evidence",
            "blue"
        )
    with c3:
        card(
            "Extraction value found",
            pct(extraction_pct) if extraction_pct is not None else "N/A",
            "%s of %s ground-truth rows" % (
                extraction.get("value_found", 0),
                extraction.get("ground_truth_rows", 0)
            ),
            "gold"
        )
    with c4:
        card(
            "Value + page correct",
            pct(page_pct) if page_pct is not None else "N/A",
            "Extraction verification",
            "green"
        )

    st.markdown('<div class="section-label">Questionnaire status distribution</div>',
                unsafe_allow_html=True)

    left, right = st.columns([1, 1.5])

    with left:
        if total_questions:
            status_data = [
                {"Status": k, "Count": v}
                for k, v in status_counts.items() if v
            ]
            chart = alt.Chart(pd.DataFrame(status_data)).mark_arc(
                innerRadius=72,
                outerRadius=112
            ).encode(
                theta=alt.Theta("Count:Q"),
                color=alt.Color(
                    "Status:N",
                    scale=alt.Scale(
                        domain=[
                            "Answered", "Partially answered",
                            "Not found", "Other"
                        ],
                        range=[
                            "#10b981", "#f59e0b",
                            "#ef4444", "#64748b"
                        ]
                    ),
                    legend=alt.Legend(orient="bottom")
                ),
                tooltip=["Status:N", "Count:Q"]
            ).properties(height=320)
            st.altair_chart(chart, width="stretch")
        else:
            st.info("No questionnaire answers are available.")

    with right:
        st.markdown("#### ESG category completion")
        category_rows = []

        for name, counts in category_counts.items():
            total = counts["total"]
            done = counts["answered"]
            category_rows.append({
                "Category": name,
                "Answered": done,
                "Remaining": total - done,
                "Completion %": round(done / total * 100, 1) if total else 0
            })

        if category_rows:
            cat_df = pd.DataFrame(category_rows)
            long_df = cat_df.melt(
                id_vars=["Category", "Completion %"],
                value_vars=["Answered", "Remaining"],
                var_name="Status",
                value_name="Questions"
            )
            chart = alt.Chart(long_df).mark_bar(
                cornerRadius=5
            ).encode(
                x=alt.X("Category:N", title=None),
                y=alt.Y("Questions:Q", title="Number of questions"),
                color=alt.Color(
                    "Status:N",
                    scale=alt.Scale(
                        domain=["Answered", "Remaining"],
                        range=["#10b981", "#334155"]
                    )
                ),
                tooltip=[
                    "Category:N", "Status:N", "Questions:Q",
                    "Completion %:Q"
                ]
            ).properties(height=300)
            st.altair_chart(chart, width="stretch")
            st.dataframe(cat_df, hide_index=True, width="stretch")
        else:
            st.info("Category analytics will appear when questionnaire data is available.")

    st.markdown('<div class="section-label">Recent workflows</div>',
                unsafe_allow_html=True)
    if workflows:
        wf_df = pd.DataFrame(workflows)
        st.dataframe(wf_df, hide_index=True, width="stretch")
    else:
        st.info("No workflow records are available.")


# --------------------------------------------------
# TAB 2: ESG ANALYTICS
# --------------------------------------------------

with tabs[1]:
    st.subheader("ESG performance analytics")
    st.caption(
        "Values below are extracted from actual questionnaire evidence. "
        "Different units are not combined into a single misleading score."
    )

    if evidence_rows:
        ev_df = pd.DataFrame(evidence_rows)

        st.markdown("#### Extracted ESG metric values")

        metric_summary = ev_df.copy()
        metric_summary["Display value"] = metric_summary.apply(
            lambda r: (
                number(r["Value"], 2)
                + (" " + str(r["Unit"]) if pd.notna(r["Unit"]) else "")
            ),
            axis=1
        )

        st.dataframe(
            metric_summary[
                ["Metric", "Display value", "Financial year",
                 "Document", "Page", "Boundary"]
            ],
            hide_index=True,
            width="stretch"
        )

        st.markdown("#### Metric values by question")

        chart_df = ev_df.copy()
        chart_df["Metric display"] = chart_df["Metric"].fillna("Unknown")
        chart_df["Numeric value"] = pd.to_numeric(
            chart_df["Value"], errors="coerce"
        )
        chart_df = chart_df.dropna(subset=["Numeric value"])

        if not chart_df.empty:
            chart = alt.Chart(chart_df).mark_bar(
                cornerRadiusTopRight=5
            ).encode(
                x=alt.X("Numeric value:Q", title="Reported value"),
                y=alt.Y(
                    "Metric display:N",
                    sort="-x",
                    title=None
                ),
                color=alt.value("#14b8a6"),
                tooltip=[
                    "Metric display:N",
                    "Numeric value:Q",
                    "Unit:N",
                    "Financial year:N",
                    "Document:N",
                    "Page:Q"
                ]
            ).properties(height=max(220, 55 * len(chart_df)))
            st.altair_chart(chart, width="stretch")

        st.caption(
            "Metric values have different units. Compare values only "
            "within the same metric, reporting boundary and unit."
        )
    else:
        st.info("No evidence-backed ESG metrics are available for this workflow.")

    st.markdown("#### Accuracy indicators")

    a1, a2, a3 = st.columns(3)
    with a1:
        card(
            "Autofill accuracy",
            pct(autofill_pct) if autofill_pct is not None else "N/A",
            "% correct among ground-truth questions",
            "green"
        )
    with a2:
        card(
            "Evidence match",
            pct(autofill.get("evidence_match_pct"))
            if autofill.get("evidence_match_pct") is not None else "N/A",
            "Evidence matching ground truth",
            "blue"
        )
    with a3:
        card(
            "Validation pass rate",
            pct(autofill.get("validation_pass_rate_pct"))
            if autofill.get("validation_pass_rate_pct") is not None else "N/A",
            "Automated validation",
            "gold"
        )


# --------------------------------------------------
# TAB 3: QUESTIONNAIRE INTELLIGENCE
# --------------------------------------------------

with tabs[2]:
    st.subheader("Questionnaire intelligence")
    st.caption("Question-level answer status, confidence and evidence coverage.")

    q1, q2, q3, q4 = st.columns(4)

    with q1:
        card("Total questions", total_questions, "Selected workflow", "blue")
    with q2:
        card("Answered", answered_count, "Successfully answered", "green")
    with q3:
        card("Not found", status_counts["Not found"], "Requires attention", "red")
    with q4:
        card("Evidence-backed", with_evidence, "Questions with source evidence", "gold")

    if question_rows:
        qdf = pd.DataFrame(question_rows)

        st.markdown("#### Answer status distribution")
        status_chart_df = pd.DataFrame([
            {"Status": k, "Count": v}
            for k, v in status_counts.items()
        ])

        chart = alt.Chart(status_chart_df).mark_bar(
            cornerRadiusTopRight=6
        ).encode(
            x=alt.X("Status:N", title=None, sort=None),
            y=alt.Y("Count:Q", title="Questions"),
            color=alt.Color(
                "Status:N",
                scale=alt.Scale(
                    domain=[
                        "Answered", "Partially answered",
                        "Not found", "Other"
                    ],
                    range=[
                        "#10b981", "#f59e0b",
                        "#ef4444", "#64748b"
                    ]
                ),
                legend=None
            ),
            tooltip=["Status:N", "Count:Q"]
        ).properties(height=270)
        st.altair_chart(chart, width="stretch")

        st.markdown("#### Questionnaire answer register")
        st.dataframe(
            qdf,
            hide_index=True,
            width="stretch",
            column_config={
                "Confidence": st.column_config.ProgressColumn(
                    "Confidence %",
                    min_value=0,
                    max_value=100,
                    format="%.1f%%"
                )
            }
        )

        selected_id = st.selectbox(
            "Inspect an individual question",
            qdf["Question ID"].tolist(),
            format_func=lambda x: next(
                (
                    str(r["Question"])[:100]
                    for r in question_rows
                    if r["Question ID"] == x
                ),
                str(x)
            )
        )

        selected = next(
            (a for a in answers if a.get("answer_id") == selected_id),
            None
        )

        if selected:
            st.markdown("#### Selected answer details")
            st.write("**Question:**", selected.get("question"))
            st.write("**Answer:**", selected.get("answer_text") or selected.get("answer_value"))
            st.write("**Status:**", selected.get("status"))
            st.write("**Reasoning:**", selected.get("reasoning") or "Not supplied")

            if selected.get("evidence"):
                st.write("**Supporting evidence:**")
                st.dataframe(
                    pd.DataFrame(selected["evidence"]),
                    hide_index=True,
                    width="stretch"
                )
            else:
                st.warning("No supporting evidence is linked to this answer.")
    else:
        st.info("No questionnaire answers are available.")


# --------------------------------------------------
# TAB 4: EVIDENCE EXPLORER
# --------------------------------------------------

with tabs[3]:
    st.subheader("Evidence intelligence")
    st.caption("Trace every answer back to its original source document.")

    e1, e2, e3 = st.columns(3)

    with e1:
        card("Evidence records", len(evidence_rows), "Linked to answers", "green")
    with e2:
        card("Questions with evidence", with_evidence, "Evidence-backed questions", "blue")
    with e3:
        card(
            "Evidence coverage",
            pct(evidence_coverage),
            "Of selected questionnaire questions",
            "gold"
        )

    if evidence_rows:
        edf = pd.DataFrame(evidence_rows)

        search = st.text_input(
            "Search metric, document or question",
            placeholder="Search water, energy, emissions..."
        )

        if search:
            mask = edf.astype(str).apply(
                lambda col: col.str.contains(search, case=False, na=False)
            ).any(axis=1)
            edf = edf[mask]

        st.dataframe(
            edf,
            hide_index=True,
            width="stretch"
        )

        st.download_button(
            "Download evidence register (CSV)",
            edf.to_csv(index=False).encode("utf-8"),
            file_name="esg_evidence_register.csv",
            mime="text/csv"
        )
    else:
        st.info("Evidence records will appear when answers have linked sources.")


# --------------------------------------------------
# TAB 5: AI OPERATIONS
# --------------------------------------------------

with tabs[4]:
    st.subheader("AI operations and agent monitoring")
    st.caption("Performance information from the 12-agent backend.")

    m1, m2, m3, m4 = st.columns(4)

    with m1:
        card("LLM calls", number(llm.get("calls", 0), 0), "Recorded calls", "blue")
    with m2:
        card("LLM errors", number(llm.get("errors", 0), 0), "Recorded failures", "red")
    with m3:
        card(
            "Average latency",
            number(llm.get("avg_latency_ms", 0), 0) + " ms",
            "Average model response",
            "gold"
        )
    with m4:
        card(
            "Retries",
            number(llm.get("retries", 0), 0),
            "Recorded retries",
            "blue"
        )

    m5, m6, m7 = st.columns(3)

    with m5:
        card(
            "Prompt tokens",
            number(llm.get("prompt_tokens", 0), 0),
            "Total prompt tokens",
            "blue"
        )
    with m6:
        card(
            "Completion tokens",
            number(llm.get("completion_tokens", 0), 0),
            "Total completion tokens",
            "green"
        )
    with m7:
        card(
            "LLM cost",
            "$" + number(llm.get("cost_usd", 0), 4),
            "Recorded cost",
            "gold"
        )

    st.markdown("#### Agent execution performance")

    if agent_data:
        adf = pd.DataFrame(agent_data)
        st.dataframe(adf, hide_index=True, width="stretch")

        chart_data = adf.melt(
            id_vars=["agent_name"],
            value_vars=["ok", "failed"],
            var_name="Result",
            value_name="Runs"
        )

        chart = alt.Chart(chart_data).mark_bar(
            cornerRadius=4
        ).encode(
            x=alt.X("agent_name:N", sort="-y", title=None),
            y=alt.Y("Runs:Q", title="Executions"),
            color=alt.Color(
                "Result:N",
                scale=alt.Scale(
                    domain=["ok", "failed"],
                    range=["#10b981", "#ef4444"]
                )
            ),
            tooltip=["agent_name:N", "Result:N", "Runs:Q"]
        ).properties(height=350)

        st.altair_chart(chart, width="stretch")
    else:
        st.info("Agent monitoring data is not available.")

    with st.expander("Recent agent errors"):
        errors = as_list(monitoring.get("agent_errors"))
        if errors:
            st.dataframe(pd.DataFrame(errors), hide_index=True, width="stretch")
        else:
            st.success("No agent errors are currently recorded.")

    with st.expander("Recent LLM errors"):
        errors = as_list(monitoring.get("llm_errors"))
        if errors:
            st.dataframe(pd.DataFrame(errors), hide_index=True, width="stretch")
        else:
            st.success("No LLM errors are currently recorded.")


# --------------------------------------------------
# TAB 6: AUDIT AND QUALITY
# --------------------------------------------------

with tabs[5]:
    st.subheader("Audit, approvals and quality assurance")

    au1, au2, au3 = st.columns(3)

    with au1:
        card("Audit records", len(audit), "Available audit history", "blue")
    with au2:
        card("Approvals", len(approvals), "Recorded approval decisions", "green")
    with au3:
        card(
            "Ground-truth rows",
            extraction.get("ground_truth_rows", 0),
            "Extraction evaluation sample",
            "gold"
        )

    st.markdown("#### Audit history")

    if audit:
        audit_df = pd.DataFrame(audit)
        st.dataframe(
            audit_df,
            hide_index=True,
            width="stretch"
        )

        st.download_button(
            "Download audit history (CSV)",
            audit_df.to_csv(index=False).encode("utf-8"),
            file_name="esg_audit_history.csv",
            mime="text/csv"
        )
    else:
        st.info("No audit records are available.")

    st.markdown("#### Approval history")

    if approvals:
        st.dataframe(
            pd.DataFrame(approvals),
            hide_index=True,
            width="stretch"
        )
    else:
        st.info("No approval records have been created yet.")

    st.markdown("#### Extraction quality")

    quality = pd.DataFrame([
        {
            "Measure": "Value found",
            "Percentage": extraction.get("value_found_pct", 0)
        },
        {
            "Measure": "Value and page correct",
            "Percentage": extraction.get("value_and_page_pct", 0)
        },
        {
            "Measure": "Autofill accuracy",
            "Percentage": autofill.get("autofill_accuracy_pct", 0)
        },
        {
            "Measure": "Evidence match",
            "Percentage": autofill.get("evidence_match_pct", 0)
        },
        {
            "Measure": "Evidence coverage",
            "Percentage": autofill.get("evidence_coverage_pct", 0)
        },
        {
            "Measure": "Validation pass rate",
            "Percentage": autofill.get("validation_pass_rate_pct", 0)
        }
    ])

    st.dataframe(quality, hide_index=True, width="stretch")

    quality_chart = alt.Chart(quality).mark_bar(
        cornerRadiusTopRight=5
    ).encode(
        x=alt.X("Percentage:Q", scale=alt.Scale(domain=[0, 100])),
        y=alt.Y("Measure:N", sort="-x", title=None),
        color=alt.value("#14b8a6"),
        tooltip=["Measure:N", "Percentage:Q"]
    ).properties(height=300)

    st.altair_chart(quality_chart, width="stretch")


# --------------------------------------------------
# TAB 7: ASK ESG INTELLIGENCE
# --------------------------------------------------

with tabs[6]:
    st.subheader("Ask ESG Intelligence")
    st.caption(
        "Ask a question using company, financial year and reporting boundary. "
        "Answers are generated from retrieved evidence."
    )

    with st.form("esg_question_form"):
        ask_company = st.text_input("Company", value=str(company))
        ask_fy = st.selectbox(
            "Financial year",
            ["FY2024-25", "FY2023-24", "FY2022-23"]
        )
        ask_boundary = st.selectbox(
            "Reporting boundary",
            ["Standalone", "Consolidated"]
        )
        question = st.text_area(
            "Your ESG question",
            placeholder="Example: What is the total water consumption?",
            height=100
        )

        submitted = st.form_submit_button(
            "Ask ESG Intelligence",
            width="stretch"
        )

    if submitted:
        if not ask_company.strip() or len(question.strip()) < 5:
            st.warning("Enter a company and a question of at least five characters.")
        else:
            with st.spinner("Retrieving and verifying ESG evidence..."):
                result = call(
                    "POST",
                    "/public/ask",
                    json={
                        "company": ask_company.strip(),
                        "fy": ask_fy,
                        "boundary": ask_boundary,
                        "question": question.strip()
                    }
                )

            if result:
                st.markdown("#### Answer")
                status = result.get("status", "unknown")

                if status == "answered":
                    st.success(result.get("answer", "Answer returned."))
                else:
                    st.warning(result.get("answer", "Evidence was insufficient."))

                st.write("**Status:**", status)
                st.write("**Confidence:**", pct(
                    float(result.get("confidence") or 0) * 100
                ))
                st.write("**Reasoning:**", result.get("reasoning", ""))

                sources = result.get("sources") or []
                if sources:
                    st.markdown("#### Verified source evidence")
                    st.dataframe(
                        pd.DataFrame(sources),
                        hide_index=True,
                        width="stretch"
                    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()
st.caption(
    "ESG Intelligence Platform · Live backend analytics · "
    "Values and percentages are derived from available project records."
)

# --------------------------------------------------
# TAB 8: DOCUMENT UPLOAD & PROCESSING
# --------------------------------------------------

with tabs[7]:
    st.subheader("Document Upload & Processing")
    st.caption("Public document upload. Workflow execution is restricted to administrators.")

    upload_company = st.text_input(
        "Company name",
        value=str(company),
        key="upload_company"
    )

    upload_fy = st.selectbox(
        "Financial year",
        ["FY2024-25", "FY2023-24", "FY2022-23"],
        key="upload_fy"
    )

    uploaded_file = st.file_uploader(
        "Upload ESG document",
        type=["pdf", "xlsx", "docx"],
        help="Maximum file size: 60 MB"
    )

    if st.button("Upload Document", width="stretch"):
        if not upload_company.strip():
            st.error("Enter a company name.")
        elif uploaded_file is None:
            st.error("Select a document first.")
        else:
            with st.spinner("Uploading document..."):
                upload_result = call(
                    "POST",
                    "/upload",
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            uploaded_file.type or "application/octet-stream"
                        )
                    }
                )

            if upload_result and upload_result.get("path"):
                st.session_state["esg_uploaded_path"] = upload_result["path"]
                st.session_state["esg_uploaded_filename"] = uploaded_file.name
                st.session_state["esg_uploaded_company"] = upload_company.strip()
                st.session_state["esg_uploaded_fy"] = upload_fy
                st.success("Document uploaded successfully.")
                st.write("**File:**", uploaded_file.name)
                st.write("**File size:**", number(upload_result.get("bytes", 0), 0), "bytes")

    saved_path = st.session_state.get("esg_uploaded_path")

    if saved_path:
        st.markdown("#### Uploaded document")
        st.write(st.session_state.get("esg_uploaded_filename", "Uploaded document"))

        st.divider()
        st.markdown("#### Administrator workflow controls")

        admin_key = st.text_input(
            "Admin key",
            type="password",
            key="esg_admin_key_input"
        )

        if admin_key:
            questionnaire_path = st.text_input(
                "Questionnaire file",
                value="data/questionnaire/esg_questionnaire.xlsx",
                key="esg_questionnaire_path"
            )

            if st.button("Start ESG Processing Workflow", width="stretch"):
                with st.spinner("Starting the ESG agent workflow..."):
                    workflow_result = call(
                        "POST",
                        "/workflows",
                        headers={"X-Admin-Key": admin_key},
                        json={
                            "company": st.session_state.get("esg_uploaded_company", upload_company.strip()),
                            "fy": st.session_state.get("esg_uploaded_fy", upload_fy),
                            "questionnaire": questionnaire_path.strip(),
                            "paths": [saved_path],
                            "objective": "Extract and analyse uploaded ESG documents and auto-fill the questionnaire"
                        }
                    )

                if workflow_result:
                    workflow_id = workflow_result.get("workflow_id")
                    if workflow_id is not None:
                        st.session_state["esg_active_workflow"] = workflow_id
                        st.success("Workflow started successfully.")
                        st.metric("Workflow ID", str(workflow_id))
                    else:
                        st.warning("The API did not return a workflow ID.")
                        st.json(workflow_result)
        else:
            st.info("Workflow execution requires an administrator key. Public uploads do not require one.")

    active_workflow = st.session_state.get("esg_active_workflow")

    if active_workflow is not None:
        st.divider()
        st.markdown("#### Workflow monitoring")
        st.write("**Active workflow ID:**", active_workflow)

        if st.button("Refresh Workflow Status", width="stretch"):
            with st.spinner("Retrieving workflow status..."):
                status_result = call(
                    "GET",
                    "/workflows/" + str(active_workflow)
                )

            if status_result:
                st.json(status_result)