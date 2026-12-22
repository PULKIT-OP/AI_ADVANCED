from openai import OpenAI
import os
from dotenv import load_dotenv
import time

load_dotenv()

messages = []   # here we store the previous conversation in a list. And pass it to llm along with our current user input. So that llm can answer accordingly.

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
    
    print("Assistant: ", response.choices[0].message.content)
    print(f"Execution Time: {end_time - start_time:.2f} seconds\n")
    
    
    ## As we know LLMs are stateless, they cant remember things from previous conversation. So we worked on that in this version.
    ## Here we moved further and added context window so that our assistant can remember the previous conversation and can answer accordingly.
    
    