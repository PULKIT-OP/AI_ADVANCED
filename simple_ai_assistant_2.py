from openai import OpenAI
import os
from dotenv import load_dotenv
import time

load_dotenv()

while True:
    user_input = input("You: ")
    
    if user_input.lower() in ["exit", "quit", "bye"]:
        print("Goodbye!")
        break
    
    client = OpenAI(
        base_url = os.getenv("BASE_URL"),
        api_key = os.getenv("API_KEY"),
    )

    start_time = time.time()
    response = client.chat.completions.create(
        model = os.getenv("MODEL"),
        messages = [
            {
                "role": "user",
                "content": user_input
            }
        ]
    )

    end_time = time.time()
    print("Assistant: ", response.choices[0].message.content)
    print("Role: ", response.choices[0].message.role)
    print(f"\nExecution Time: {end_time - start_time:.2f} seconds")
    
    # Here we tried to make it better than the first version, here we have developed a simple LOOP, that looks like a normal chatbot. and the rest functionality remains same