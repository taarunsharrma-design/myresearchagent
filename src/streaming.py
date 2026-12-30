from typing import Callable, Generator, Optional
from src.graph.workflow import app

def _extract_text(content)->str: # A private helper function to normalize model message content into a plane string
    if isinstance(content, str):
        return content # It returns the content direclty when the model already emits a plain string
    if isinstance(content, list): # Handles structured or multipart content
        parts=[]
        for item in content:
            if isinstance(item,str):
                parts.append(item)
            elif isinstance(item, dict) and item.get("type")=="text":
                parts.append(item.get("text",""))
        return "".join(parts)
    return ""

on_final_state=[]

def stream_research(
        query:str,
        on_error=None,
        summary_node_name:str="summarizer",
        on_status:Optional[Callable[[str],None]]=None,
        on_final_state:Optional[Callable[[dict],None]]=None,) ->Generator[str,None,None]:
    initial_state={
            "query":query,
            "search_result":[],
            "summary":"",
            "fact_check_score":0.0,
            "retry_count":0,
            "status":"initialized",
    }
    latest_state=dict(initial_state)
    for chunk in app.stream(
        initial_state,
        stream_mode=["messages","custom","updates"],
        version="v2",
    ):
        chunk_type=chunk["type"]
        data=chunk["data"]
        if chunk_type=="custom":
            if on_status and isinstance(data,dict) and data.get("status"):
                on_status(data["status"])

        elif chunk_type=="updates":
            for _,node_update in data.items():
                if isinstance(node_update,dict):
                    latest_state.update(node_update)
        elif chunk_type=="messages":
            message_chunk, metadata=data
            if metadata.get("langgraph_node")==summary_node_name:
                text=_extract_text(getattr(message_chunk,"content",""))
                if text:
                    yield text
    if on_final_state:
        on_final_state(latest_state)




    




                
