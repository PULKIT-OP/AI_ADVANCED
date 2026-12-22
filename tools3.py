## Standard Libraries Imports
import os
from datetime import datetime
import json
## Third Party Imports
import requests
from tavily import TavilyClient
## Local Imports
from utilities.utilities import log
from rag import search


def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_city_weather(city):
    url = f"https://www.wttr.in/{city}?format=3"
    response = requests.get(url)
    response.raise_for_status()  # It raises an HTTPError if something goes wrong with the request
    return response.text


def web_search(query):
    api_key = os.getenv("TAVILY_API_KEY")
    client = TavilyClient(api_key=api_key)
    search_results = client.search(query, max_results=1)
    return search_results["results"][0]["content"]


def get_user_city():
    return "Delhi"


def search_knowledge_base(query):
    result = search(query, top_k=3)
    
    log(f"📚  Knowledge Base Search: {query}")
    for r in result:
        log(f"  ↳ Score: {r['score']:.2f} - {r['source']} - #{r['chunk_id']}")
    
    blocks = []
    for r in result:
        sourceFileName = r["source"]
        chunkID = r["chunk_id"]
        chunkText = r["text"]
        
        header = f"[{sourceFileName} - #{chunkID}]"
        block = f"{header}\n{chunkText}"
        
        blocks.append(block)

    return "\n\n".join(blocks)

TOOLS = [
    {
        "type" : "function",
        "function" : {
            "name" : "get_current_time",
            "description" : "Returns the current date and time in the format YYYY-MM-DD HH:MM:SS",
            "parameters" : {
                "type" : "object",
                "properties" : {}
            }
        }
    },
    {
        "type" : "function",
        "function" : {
            "name" : "get_city_weather",
            "description" : "Returns the current weather for a given city",
            "parameters" : {
                "type" : "object",
                "properties" : {
                    "city" : {
                        "type" : "string",
                        "description" : "The name of the city to get the weather for"
                    }
                },
                "required" : ["city"]
            }
        }
    },
    {
        "type" : "function",
        "function" : {
            "name" : "web_search",
            "description" : "Searches the web for a given query and returns the top result. Use it if you have no idea about some topic or user mentions words like latest, recently, etc.",
            "parameters" : {
                "type" : "object",
                "properties" : {
                    "query" : {
                        "type" : "string",
                        "description" : "The search query"
                    }
                },
                "required" : ["query"]
            }
        }
    },
    {
        "type" : "function",
        "function" : {
            "name" : "get_user_city",
            "description" : "Returns the city of the user based on their IP address.",
            "parameters" : {
                "type" : "object",
                "properties" : {}
            }
        }
    },
    {
        "type" : "function",
        "function" : {
            "name" : "search_knowledge_base",
            "description" : "Search the knowledge base for the query related to Zorvex Technologies.",
            "parameters" : {
                "type" : "object",
                "properties" : {
                    "query" : {
                        "type" : "string",
                        "description" : "Searches the Zorvex Technologies company knowledge base: leave, medical, HR, hiring, tech, incident reports and travel expense policies. Tse it for any question about company policies or documents.returns the most relevant passages with their source."
                    }
                },
                "required" : ["query"]
            }
        }
    }
]


FUNCTION_NAME_TO_FUNCTION_MAP = {
    "get_current_time" : get_current_time,
    "get_city_weather" : get_city_weather,
    "web_search" : web_search,
    "get_user_city" : get_user_city,
    "search_knowledge_base" : search_knowledge_base
}


def call_tools(tool_call):
    func_name = tool_call.function.name
    func_args = {}
    
    try:
        func_args = json.loads(tool_call.function.arguments or "{}")
        log(f"🛠️  {func_name} called with {func_args}")
        fn = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
        fn_result = fn(**func_args)
    except Exception as e:
        fn_result = f"Error executing tool '{func_name}': {e}"
    
    log(f"   ↳ Result: {fn_result}")
    return str(fn_result)