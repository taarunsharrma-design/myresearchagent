import os
import requests
import streamlit as st

st.set_page_config(
    page_title="research agent",
    layout="centered",
)

# sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


from src.streaming import stream_research  # noqa: E402

api_url = ""
try:
    api_url = str(st.secrets.get("API_URL", "")).strip()
except Exception:
    api_url = os.environ.get("API_URL", "").strip()

st.title("research agent")
query = st.text_input(
    "What would you like to explore?",
    placeholder="example explain agentic ai",
    label_visibility="collapsed",
)

if st.button("run research", type="primary"):
    clean_query = query.strip()
    if not clean_query:
        st.warning("Please enter a valid research topic.")
    elif not api_url:
        st.error("api url not configured, added in secrets")
    else:
        final_holder = {}
        error_holder = {}
        summary_area = st.empty()
        buffer = {"text": ""}

        with st.status("running research pipeline", expanded=True) as status_box:
            def handle_status(msg: str) -> None:
                status_box.write(msg)
                if "drafting summary" in msg.lower():
                    buffer["text"] = ""
                    summary_area.empty()

            def handle_error(err: str) -> None:
                error_holder["message"] = err
                status_box.write(f"error: {err}")

            try:
                for token in stream_research(
                    query=clean_query,
                    summary_node_name="summarizer",  # verify against workflow.py
                    on_status=handle_status,
                    on_error=handle_error,
                    on_final_state=lambda state: final_holder.update(state),
                ):
                    buffer["text"] += token
                    summary_area.markdown(buffer["text"])
            except Exception as exc:
                error_holder["message"] = str(exc)
                status_box.write(f"error: {exc}")

            if error_holder:
                status_box.update(label="research failed", state="error", expanded=True)
            else:
                status_box.update(label="research complete", state="complete", expanded=False)

        if final_holder.get("summary"):
            summary_area.markdown(final_holder["summary"])

        if error_holder:
            st.error(error_holder["message"])

        if final_holder:
            score = final_holder.get("fact_check_score", 0.0)
            retries = final_holder.get("retry_count", 0)
            st.caption(f"fact-check score: {score} | retries: {retries}")
