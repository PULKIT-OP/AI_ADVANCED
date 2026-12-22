from openai import OpenAI
import time

client = OpenAI(
    base_url = "http://localhost:11434/v1",
    api_key = "dummy_api_key",
)

start_time = time.time()
response = client.chat.completions.create(
    model = "qwen3:4b-instruct",
    messages = [
        {
            "role": "user",
            "content": "Hello, Qwen! Who is the current president of the United States?"
        }
    ]
)

end_time = time.time()

print("LLM Response: \n")
print(response.choices[0].message.content)
print(f"\nExecution Time: {end_time - start_time:.2f} seconds")

# Here we have developed a simple AI assistant that interacts with the Qwen-3 model. The assistant takes user input, sends it to the model, and displays the response along with the execution time.