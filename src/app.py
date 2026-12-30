import os
import requests
import streamlit as st

st.set_page_config(
    page_title="research agent",
    layout="centered",
)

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
        st.error("API_URL is not configured. Add it to Streamlit Secrets or environment variables.")
    else:
        final_holder = {}
        error_holder = {}
        summary_area = st.empty()

        with st.status("running research pipeline on AWS Lambda", expanded=True) as status_box:
            try:
                status_box.write("sending request to backend...")
                response = requests.post(
                    api_url,
                    json={"query": clean_query},
                    timeout=120,
                )
                response.raise_for_status()
                data = response.json()

                # Handle API Gateway responses that wrap the JSON payload inside "body"
                if isinstance(data, dict) and isinstance(data.get("body"), str):
                    import json
                    data = json.loads(data["body"])

                final_holder.update(data)
            except requests.exceptions.RequestException as exc:
                error_holder["message"] = f"Request failed: {exc}"
                status_box.write(f"error: {error_holder['message']}")
            except Exception as exc:
                error_holder["message"] = str(exc)
                status_box.write(f"error: {exc}")

            if error_holder:
                status_box.update(label="research failed", state="error", expanded=True)
            else:
                status_box.update(label="research complete", state="complete", expanded=False)

        if final_holder.get("summary"):
            summary_area.markdown(final_holder["summary"])
        elif final_holder and not error_holder:
            summary_area.write(final_holder)

        if error_holder:
            st.error(error_holder["message"])

        if final_holder:
            score = final_holder.get("fact_check_score", 0.0)
            retries = final_holder.get("retry_count", 0)
            st.caption(f"fact-check score: {score} | retries: {retries}")
