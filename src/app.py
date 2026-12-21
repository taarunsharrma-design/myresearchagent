import streamlit as st
import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.graph.workflow import app
from src.streaming import stream_research
API_URL="https://6ft9pqf6hk.execute-api.us-east-1.amazonaws.com"
st.set_page_config(
    page_title="research agent",
    layout="centered"
)
st.title("research agent")
query=st.text_input("What would you like to explore?",placeholder="example explain agentic ai", label_visibility="collapsed")
col1,col2=st.columns([1,4])
#with col1:
    #run_btn=st.button("run research", type="primary",use_container_width=True)

if st.button("run research") and query.strip():
    final_holder={}
    status_box=st.status("running research pipeline", expanded=True)
    summary_area=st.empty()
    buffer={"text":""}

    def handle_status(msg:str):
        status_box.write(msg)
        # a new summarizer run (first attempt or retry) -> clear the old draft
        if msg=="drafting summary":
            buffer["text"]=""
            summary_area.empty()

    for token in stream_research(
        query=query.strip(),
        summary_node_name="summarizer",
        on_status=handle_status,
        on_final_state=lambda state:final_holder.update(state),
    ):
        buffer["text"]+=token
        summary_area.markdown(buffer["text"])

    status_box.update(label="research complete", state="complete", expanded=False)

    # final summary from state (covers the no-results path and guarantees the last attempt is shown)
    if final_holder.get("summary"):
        summary_area.markdown(final_holder["summary"])
    if final_holder:
        st.caption(
            f"fact-checkscore:{final_holder.get("fact_check_score",0.0)} | "
            f"retries:{final_holder.get("retry_count",0)}"
        )


