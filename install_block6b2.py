part2 = r'''with t_mon:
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
    aq = {"limit": 200}
    if sel:
        aq["workflow_id"] = sel
    st.dataframe(pd.DataFrame(call("GET", "/audit", params=aq) or []))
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

with open("frontend/dashboard.py", "a", encoding="utf-8", newline="\n") as f:
    f.write(part2)
print("appended part 2", len(part2), "bytes")