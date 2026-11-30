"""Local demo app (Step 8, D-009). Run from the repo root: streamlit run app/streamlit_app.py

Synthetic data only. The app reads the bundled synthetic cases; it has no file upload.
.streamlit/config.toml binds it to 127.0.0.1 and turns off usage statistics.
"""

import streamlit as st

from pacheck import app_logic
from pacheck.llm.anthropic_client import AnthropicClient
from pacheck.outputs import to_json
from pacheck.payload import load_wording
from pacheck.rules import load_policy
from pacheck.summary import render_note

st.set_page_config(page_title="PA requirements checker (synthetic demo)", layout="wide")


@st.cache_resource
def policy_and_wording():
    return load_policy(), load_wording()


policy, wording = policy_and_wording()
cases = app_logic.list_cases()

st.title("Prior authorization documentation requirements checker")
st.caption(
    "Synthetic demo. Every patient here is synthetic, and SHP-PA-CPAP-001 is a synthetic "
    "payer policy. Not for clinical, coverage or submission decisions."
)

with st.sidebar:
    st.header("Case")
    case = st.selectbox("Synthetic patient", cases, format_func=lambda c: c.label)
    as_of = st.date_input("As-of date", value=case.as_of, key=f"as_of_{case.case_id}")
    st.caption(f"Default as-of date for {case.case_id}: {case.as_of.isoformat()}")

check = app_logic.run_check(case, as_of, policy, wording)

st.subheader(f"{case.case_id} on {as_of.isoformat()} ({check.gap_report['policy']})")
st.write(" · ".join(f"{label}: {n}" for label, n in app_logic.status_counts(check).items()))
st.dataframe(app_logic.status_rows(check, wording), hide_index=True)

st.subheader("Coordinator note")
st.caption("Built from the approved policy wording (template). No model is called.")
st.markdown(render_note(check.template))

st.subheader("Outputs")
left, right = st.columns(2)
with left:
    st.download_button(
        "Download QuestionnaireResponse (JSON)",
        to_json(check.questionnaire_response),
        file_name=f"{case.case_id}-questionnaire-response.json",
        mime="application/json",
    )
    with st.expander("QuestionnaireResponse"):
        st.code(to_json(check.questionnaire_response), language="json")
with right:
    st.download_button(
        "Download gap report (JSON)",
        to_json(check.gap_report),
        file_name=f"{case.case_id}-gap-report.json",
        mime="application/json",
    )
    with st.expander("Gap report"):
        st.code(to_json(check.gap_report), language="json")

with st.expander("Experimental: AI wording (off by default)"):
    st.warning(app_logic.AI_STATUS)
    payload_text, sha = app_logic.payload_preview(check)
    st.write("This is the exact payload that would be sent. It has no patient values or dates.")
    st.code(payload_text, language="json")
    st.write(f"SHA-256: `{sha}`")
    if not app_logic.api_key_present():
        st.info(
            "ANTHROPIC_API_KEY is not set, so nothing can be sent. To try this, stop the app, "
            "run `set -a; source .env; set +a`, and start it again."
        )
    else:
        model = st.radio("Model", app_logic.AI_MODELS, horizontal=True)
        approved = st.checkbox(
            "I have read this payload and approve sending it", key=f"approve_{sha}_{model}"
        )
        if st.button("Send approved payload", disabled=not approved):
            client = AnthropicClient.for_model(model)
            st.session_state[f"ai_{sha}_{model}"] = app_logic.ai_note(
                check, wording, client, approved_sha256=sha
            )
        note_result = st.session_state.get(f"ai_{sha}_{model}")
        if note_result is not None:
            if note_result.source == "model":
                st.success(f"Model note from {note_result.model}; it passed the validator.")
            else:
                st.error(f"Template used instead: {note_result.fallback_reason}.")
                for problem in note_result.problems:
                    st.write(f"- {problem}")
            st.markdown(render_note(note_result.note))
