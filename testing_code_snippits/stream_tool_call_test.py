from openai import OpenAI
from dotenv import load_dotenv
import os
from tools2 import TOOLS, call_tools
from types import SimpleNamespace
load_dotenv()

messages = [{
    "role": "user",
    "content": "What is the weather of Tokyo, Osaka, New Delhi and Luxembourg?"
}]

calls = {}      ## idx ---> tool_calls

client = OpenAI(
    base_url = os.getenv("BASE_URL"),
    api_key = os.getenv("API_KEY")
)

stream = client.chat.completions.create(
    # model = os.getenv("MODEL"),
    model = os.getenv("MODEL"),
    messages = messages,
    tools = TOOLS,
    stream = True
)

for chunk in stream:
    delta = chunk.choices[0].delta
    if delta.tool_calls:
        for tc in (delta.tool_calls or []):
            obj = calls.setdefault(
                tc.index,
                SimpleNamespace(id = None, function = SimpleNamespace(name = "", arguments = "")),
            )
            
            if tc.id:
                obj.id = tc.id
            if tc.function and tc.function.name:
                obj.function.name += tc.function.name
            if tc.function and tc.function.arguments:
                obj.function.arguments += tc.function.arguments 
                
calls_list = []
for key in sorted(calls):
    calls_list.append(calls[key])
    
    
for tool_call in calls_list:
    fn_result = call_tools(tool_call)