## Standard Libraries Imports
import os
import time
from types import SimpleNamespace
## Third Party Imports
from openai import OpenAI
from dotenv import load_dotenv
## Local Imports
from tools2 import TOOLS, call_tools     ## updated tools file
from utilities.utilities import log

load_dotenv()

messages = [] 
messages.append({
    "role": "system",
    "content": "You are a helpful, cute and humble assistant. Always answer all the questions in 100 words. Use specific tool if required."
})

MAX_STEPS = 5 # max limit for tool calls in a single user query

client = OpenAI(
    base_url = os.getenv("BASE_URL"),
    api_key = os.getenv("API_KEY"),
)

def stream_chat(history):
    stream = client.chat.completions.create(
        model = os.getenv("MODEL"),
        messages = history,
        tools = TOOLS,
        stream = True
    )
    full_response = ""
    calls = {}
    label_printed = False
    
    # streaming started
    try:
        for chunk in stream:
            if not chunk.choices:
                continue
            
            delta = chunk.choices[0].delta
            
            # step 1 check, do we have message from LLM
            if delta.content:
                if not label_printed:
                    print("🤖 Assistant: ", end="", flush=True)
                    label_printed = True
                    
                print(delta.content, end="", flush=True)
                full_response += delta.content
            
            # Step 2 check, do we have any tool calls from LLM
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
    except KeyboardInterrupt:
        print("\n Stopped by you.")
        calls = {}
        
    if label_printed:
        print()  # Move to the next line after the assistant's response
        
    calls_list = []
    for key in sorted(calls):
        calls_list.append(calls[key])
        
    return full_response, calls_list

def build_tool_calls_payload(tool_calls):
    """
    It convers tool_call into expected llist of dictionary format that our API expects in assistant
    
    """
    payload = []
    for tool_call in tool_calls:
        tool_call_dict = {
            "id" : tool_call.id,
            "type" : "function",
            "function" : {
                "name" : tool_call.function.name,
                "arguments" : tool_call.function.arguments
            }
        }
        payload.append(tool_call_dict)
    return payload

while True:
    try:
        user_input = input("😭 PULKIT: ")
        
        if user_input.lower() in ["exit", "quit", "bye"]:
            print("Goodbye!")
            break
    except KeyboardInterrupt:
        print("\nGoodbye!")
        break
    
    user_message = {"role": "user", "content": user_input}
    messages.append(user_message)
    

    start_time = time.time()
    
    
    for step in range(MAX_STEPS):
        full_response, tool_calls = stream_chat(messages)
        
        # msg = response.choices[0].message
        if not tool_calls:
            break
        
        log(f"Step {step + 1}: Model requested {len(tool_calls)} tool call(s).")
        
        # messages.append(msg)
        messages.append({
            "role" : "assistant",
            "content" : full_response,
            "tool_calls" : build_tool_calls_payload(tool_calls)
        })
        
        # Process each tool call
        for tool_call in tool_calls:
            fn_result = call_tools(tool_call)
            messages.append({
                "role" : "tool",
                "tool_id" : tool_call.id,
                "content" : str(fn_result)
            })
        
    else:
        # If we reach here, it means we hit the max steps for tool calling without getting a final answer
        fallback = "Sorry, I couldn't find the final answer within the maximum allowed steps."
        messages.append({
            "role" : "assistant",
            "content" : fallback
        })
        continue

    end_time = time.time()
    messages.append({
        "role" : "assistant",
        "content" : full_response
    })
    print(f"Execution Time: {end_time - start_time:.2f} seconds\n")
    
    
    
    ## Now we are trying to make our agent more robust and clean with modular coding
    