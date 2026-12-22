from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    base_url = os.getenv("OPEN_ROUTER_BASE_URL"),
    api_key = os.getenv("OPEN_ROUTER_API_KEY")
)

response = client.chat.completions.create(
    model = "nvidia/nemotron-3-ultra-550b-a55b:free",
    messages = [
        {
            "role" : "user",
            "content" : "Tell me all the details about the new model qwen3:4b-instruct"
        }
    ], 
    extra_body = {
        "reasoning" : {
            "enabled" : False
        }
    }
)

print(response.choices[0].message.content)