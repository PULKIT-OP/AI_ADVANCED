from openai import OpenAI
import os
import json
from dotenv import load_dotenv
import time

load_dotenv()

HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history.json")

def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            contents = file.read().strip()
            if not contents:
                return []
            history = json.loads(contents)
    except json.JSONDecodeError as error:
        raise RuntimeError(
            f"{HISTORY_FILE} contains invalid JSON. Fix or delete the file."
        ) from error

    if not isinstance(history, list):
        raise RuntimeError(f"{HISTORY_FILE} must contain a JSON list.")

    return history


def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=2, ensure_ascii=False)


messages = load_history()
model_selection = input("1. Local LLM\n2. Cloud LLM\nSelect the model you want to use (1 or 2): ")
while True:
    user_input = input("You: ")
    
    if user_input.lower() in ["exit", "quit", "bye"]:
        print("Goodbye!")
        break
    user_message = {"role": "user", "content": user_input}
    messages.append(user_message)
    save_history(messages)
    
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
    response = client.chat.completions.create(
        model = os.getenv("MODEL") if model_selection == "1" else "openai/gpt-oss-120b",
        messages = messages
    )

    end_time = time.time()
    
    assitant_message = response.choices[0].message.content
    messages.append({"role": "assistant", "content": assitant_message})
    save_history(messages)
    
    print("Assistant: ", response.choices[0].message.content)
    print(f"Execution Time: {end_time - start_time:.2f} seconds\n")
    
    
    ## Here in this 3.5 version we tried to make our assistant more robust, by adding a feature to save the conversation history in a json file. So that even if we close the program, we can still access the previous conversation.
    
    ## And when we run the program again, it will load the previous conversation from the json file and continue the conversation from where we left off.
    
    ## this is how famous LLMS remember things even when we close them
    
    