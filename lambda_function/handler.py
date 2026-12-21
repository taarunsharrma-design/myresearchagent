import json
import sys
import os
import base64
import traceback

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.graph.workflow import app
from langchain_core.tracers.langchain import wait_for_all_tracers

CORS_HEADERS = {
    "Content-Type":"application/json",
    "Access-Control-Allow-Origin":"*",
    "Access-Control-Allow-Headers":"Content-Type,Authorization",
    "Access-Control-Allow-Methods":"OPTIONS,POST",
}

def extract_payload(event:dict) -> dict:
    if not isinstance(event,dict) : 
        return {} 
    if"body" in event:
        raw_body=event.get("body")
        if not raw_body:
            return {}
        if isinstance(raw_body,str):
            if event.get("isBase64Encoded"):
                raw_body=base64.b64decode(raw_body).decode("utf-8")
            return json.loads(raw_body)
        if isinstance(raw_body,dict):
            return raw_body

        return {}

    return event





def lambda_handler(event, context):
    """aws lambda entrypoint for our multiagent research pipeline
    aws accepts json payloads such as {"query:"search question"}"""

    print(f"received lambda event:{json.dumps(event)}")

    http_method=(
        event.get("requestContext",{}).get("http",{}).get("method") or event.get("httpMethod")
    )

    if http_method=="OPTIONS":
        return {"statusCode":200,"headers":CORS_HEADERS,"body":""}

    try:
        payload=extract_payload(event)
        query=(payload.get("query") or "").strip()
        if not query:
            return {
                "statusCode":400,
                "headers":CORS_HEADERS,
                "body":json.dumps({
                "error":"missing query in the request payload",
                "status":"failed",

                }),
            }

        """if "body" in event: # via api gateway
            body =json.loads(event["body"]) if isinstance(event["body"],str) else event["body"]
            query = body.get("query","default research query")
        else: # direct invocation or aws console test or sdk call
            query = event.get("query","how is the weather today")"""

        print(f"executing research workflow for querying: {query}")

        initial_state={
                "query":query,
                "search_result":[],
                "summary":"",
                "fact_check_score":0.0,
                "retry_count":0,
                "status":"initialized"
            }
        final_state=app.invoke(initial_state)
        response_payload={ # successful response format
                "query":query,
                "summary":final_state.get("summary"),
                "fact_check_score":final_state.get("fact_check_score"),
                "retry_count":final_state.get("retry_count"),
                "status":"success"
        

        }

        return{
            "statusCode": 200,
            "headers": CORS_HEADERS,
            "body": json.dumps(response_payload)

        }

    except json.JSONDecodeError as e:
            print(f"invalid json payload:{str(e)}")
            return{
                 "statusCode": 400,
                "headers":CORS_HEADERS,
                "body": json.dumps({
                    "error":f" invalid json body : {str(e)}",
                    "status":"failed"
    
                })
            }
    except Exception as e:
        print(f"error during lambda execution:{str(e)}")
        return{
             "statusCode": 500,
            "headers":CORS_HEADERS,
            "body": json.dumps({
                "error":str(e),
                "status":"failed"

            })
        }
    finally:
        try:

            wait_for_all_tracers()
        except Exception as flush_err:
            print(f"warning:failed to flush traces:{flush_err}")
                




        