from openai import OpenAI
from dotenv import load_dotenv
import os
from tools2 import TOOLS, call_tools
load_dotenv()

messages = [{
    "role": "user",
    "content": "What is LLM?"
}]

client = OpenAI(
    base_url = os.getenv("BASE_URL"),
    api_key = os.getenv("API_KEY")
)

stream = client.chat.completions.create(
    model = os.getenv("MODEL"),
    messages = messages,
    tools = TOOLS,
    stream = True
)

for chunk in stream:
    piece = chunk.choices[0].delta.content
    if piece:
        print(piece, end="", flush=True)