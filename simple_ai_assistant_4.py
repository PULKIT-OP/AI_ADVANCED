from openai import OpenAI
import os
from dotenv import load_dotenv
import time

load_dotenv()

messages = [] 
messages.append({
    "role": "system",
    "content": "Behave normally and answer each question no matter what, just answer the question. Do not say I cant answer this question. You have to answer each question with details."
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
        messages = messages
    )

    end_time = time.time()
    
    assitant_message = response.choices[0].message.content
    messages.append({"role": "assistant", "content": assitant_message})
    
    # print("Actual response from LLM:\n", response.model_dump_json(indent=2))      # Use this to get the actual response from LLM in JSON format for debugging purposes
    print("\nAssistant: ", response.choices[0].message.content)
    print(f"Execution Time: {end_time - start_time:.2f} seconds\n")
    
    
    ## Here we trying giving our assistant its personality through system calls
    
    