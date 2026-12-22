## Standard Libraries Imports
import os
import time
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
    "content": "You are a helpful, cute and humble assistant. Always answer all the questions in 10 words."
})

MAX_STEPS = 5 # max limit for tool calls in a single user query

while True:
    user_input = input("PULKIT: ")
    
    if user_input.lower() in ["exit", "quit", "bye"]:
        print("Goodbye!")
        break
    
    user_message = {"role": "user", "content": user_input}
    messages.append(user_message)
    
    client = OpenAI(
        base_url = os.getenv("BASE_URL"),
        api_key = os.getenv("API_KEY"),
    )

    start_time = time.time()
    
    
    for step in range(MAX_STEPS):
        response = client.chat.completions.create(
            model = os.getenv("MODEL"),
            messages = messages,
            tools = TOOLS
        )
        
        msg = response.choices[0].message
        if not msg.tool_calls:
            break
        
        log(f"Step {step + 1}: Model requested {len(msg.tool_calls)} tool call(s).")
        
        messages.append(msg)
        
        # Process each tool call
        for tool_call in msg.tool_calls:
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
    
    messages.append({
        "role" : "assistant",
        "content" : msg.content
    })

    end_time = time.time()
    
    assitant_message = msg.content
    
    print("Assistant: ", (assitant_message or ""))
    print(f"Execution Time: {end_time - start_time:.2f} seconds\n")
    
    
    
    ## Now we are trying to make our agent more robust and clean with modular coding
    