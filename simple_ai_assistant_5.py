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
    "content": "You are a helpful, cute and humble assistant. Always answer in less than 50 words."
})

while True:
    user_input = input("You: ")
    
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
    response = client.chat.completions.create(
        model = os.getenv("MODEL"),
        messages = messages,
        tools = TOOLS
    )
    print("Assistant (Raw): ", str(response))
    
    msg = response.choices[0].message
    
    if msg.tool_calls:
        messages.append(msg)
        
        # Process each tool call
        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments or "{}")
            
            fn = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
            fn_result = fn(**func_args)
            
            messages.append({
                "role" : "tool",
                "tool_id" : tool_call.id,
                "content" : str(fn_result)
            })
        
        # second call to LLM after the results of all tool calls
        response = client.chat.completions.create(
            model = os.getenv("MODEL"),
            messages = messages,
        )
        
        msg = response.choices[0].message
        
        
    messages.append({
        "role" : "assistant",
        "content" : msg.content
    })

    end_time = time.time()
    
    assitant_message = msg.content
    
    print("Assistant: ", assitant_message)
    print(f"Execution Time: {end_time - start_time:.2f} seconds\n")
    
    
    
    ## Here we are trying to give access of tools, and tool calling as per need
    