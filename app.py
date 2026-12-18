import uuid

import streamlit as st
from dotenv import load_dotenv

load_dotenv()
import agent  # noqa: E402
import memory  # noqa: E402

st.set_page_config(page_title="RecallOps", layout="wide")
st.title("RecallOps")
st.write("An on-call assistant that remembers what fixed it last time.")

triage_tab, patterns_tab = st.tabs(["Triage an alert", "Find patterns"])

with triage_tab:
    alert = st.text_area("Paste the alert", "checkout-api is returning 503 errors after today's deploy")
    if st.button("Compare with and without memory", type="primary") and alert.strip():
        try:
            with st.spinner("Triaging..."):
                st.session_state.result = (alert, agent.triage(alert, False), agent.triage(alert, True))
        except Exception as e:
            st.error(f"Triage failed. Check your keys and connection. Details: {e}")

    if "result" in st.session_state:
        asked, (plain, _), (informed, used) = st.session_state.result
        left, right = st.columns(2)
        left.subheader("Without memory")
        left.markdown(plain)
        right.subheader("With Hindsight memory")
        right.markdown(informed)
        with right.expander(f"Memories recalled: {len(used)}"):
            for m in used:
                st.write("- " + m)

        st.subheader("Teach the agent what happened")
        cause = st.text_input("Actual root cause")
        fix = st.text_input("Fix you tried")
        worked = st.radio("Did it work?", ["Worked", "Failed"], horizontal=True)
        if st.button("Save to memory"):
            if not (cause.strip() and fix.strip()):
                st.warning("Enter both the root cause and the fix.")
            else:
                try:
                    memory.retain(f"Alert: {asked}\nRoot cause: {cause}\nFix tried: {fix}\nOutcome: {worked.upper()}",
                                  f"INC-{uuid.uuid4().hex[:8]}")
                    st.success("Saved. Run a similar alert to see it used.")
                except Exception as e:
                    st.error(f"Could not save: {e}")

with patterns_tab:
    q = st.text_input("Ask across all incidents", "Which fixes keep failing, and what should we do instead?")
    if st.button("Analyze history"):
        try:
            with st.spinner("Reflecting..."):
                st.markdown(memory.patterns(q))
        except Exception as e:
            st.error(f"Could not analyze: {e}")
