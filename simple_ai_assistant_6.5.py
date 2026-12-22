from openai import OpenAI
import os
from dotenv import load_dotenv
import time
from tools import TOOLS, FUNCTION_NAME_TO_FUNCTION_MAP
import json

load_dotenv()

messages = [] 
messages.append({
    "role": "system",
    "content": "You are a helpful, cute and humble assistant. Always answer all the questions."
})

MAX_STEPS = 5 # max limit for tool calls in a single user query
model_selection = input("1. Local LLM\n2. Cloud LLM\nSelect the model you want to use (1 or 2): ")

while True:
    user_input = input("You: ")
    
    if user_input.lower() in ["exit", "quit", "bye"]:
        print("Goodbye!")
        break
    
    user_message = {"role": "user", "content": user_input}
    messages.append(user_message)
    
    client = None
    if model_selection == "1":
        client = OpenAI(
            base_url = os.getenv("BASE_URL"),
            api_key = os.getenv("API_KEY"),
        )
    else:
        client = OpenAI(
            base_url = os.getenv("BASE_URL_GROQ"),
            api_key = os.getenv("GROQ_API_KEY"),
        )

    start_time = time.time()
    
    
    for step in range(MAX_STEPS):
        response = client.chat.completions.create(
            model = os.getenv("MODEL") if model_selection == "1" else "openai/gpt-oss-120b",
            messages = messages,
            tools = TOOLS
        )
        
        msg = response.choices[0].message
        if not msg.tool_calls:
            break
        messages.append(msg)
        
        # Process each tool call
        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name
            func_args = {}
            
            try:
                func_args = json.loads(tool_call.function.arguments or "{}")
                fn = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
                fn_result = fn(**func_args)
            except Exception as e:
                fn_result = f"Error executing tool '{func_name}': {e}"
            
            messages.append({
                "role" : "tool",
                "tool_call_id" : tool_call.id,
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
    
    messages.append({
        "role" : "assistant",
        "content" : msg.content
    })

    end_time = time.time()
    
    assitant_message = msg.content
    
    print("Assistant: ", assitant_message)
    print(f"Execution Time: {end_time - start_time:.2f} seconds\n")
    
    
    
    ## Now we are trying to convert our assistant into AGENT, which is capable of chain tool calling.
    ## This 6.5 version is just little different from the OG 6.0 version, it has capability of both the models offline and online
    