## Standard Libraries Imports
import os
import time
from types import SimpleNamespace
import atexit
## Third Party Imports
from openai import OpenAI
from dotenv import load_dotenv
## Local Imports
import mcp_client
from tools5 import TOOLS as LOCAL_TOOLS, call_tools as run_local_tools     ## updated tools file
from utilities.utilities import log
from testing_code_snippits.memory import list_chats, load_chat, save_chat
import long_term_memory

load_dotenv()

client = OpenAI(
    base_url = os.getenv("BASE_URL_GROQ"),
    api_key = os.getenv("GROQ_API_KEY"),
)

mcp_client.start()  # Start the MCP client and establish a connection to the server
atexit.register(mcp_client.stop)  # make sure the MCP client is stopped when the program exits/stops

TOOLS = LOCAL_TOOLS + mcp_client.TOOLS  # Combine local tools and MCP tools

SYSTEM_MESSAGE = {
    "role": "system",
    "content": "You are a helpful, humble assistant for Zorvex Technologies employees. "
                "Answer general questions (programming, science, advice) from your own knowledge. "
                "Use get_current_time, get_city_weather and get_user_city only for the current time, "
                "the weather, or the user's city. "
                "For ANY question about Zorvex policies, benefits, leave, medical cover, HR, hiring, tech processes, incident reports or travel expenses, you MUST first call search_knowledge_base. Answer company questions ONLY from the text that search_knowledge_base returns. Do not use outside knowledge for company facts. After the answer, cite the source like (leave_policy.txt #3). If the returned text does not contain the answer, say exactly: Could not find this in the knowledge base. "
                "When user tells you a lasting fact about themselves or their preferences, call remember_fact once for each fact. Do not call it for questions or one-time requests." #new addition
                "Keep answers under 100 words."
}

long_term_memory.init_db()
saved_facts = long_term_memory.list_facts()
if saved_facts:
    lines = ""
    for row in saved_facts:
        fact_id = row[0]
        fact = row[1]
        lines = lines + "- " + fact + "\n"
    SYSTEM_MESSAGE["content"] += "\n\nKnown facts about the user:\n" + lines

messages = [SYSTEM_MESSAGE] 
chat_file_path = None  # Initialize chat_file_path to None

MAX_STEPS = 5 # max limit for tool calls in a single user query


# This acts like a router: It decides where the tool call goes MCP server or local tools
def call_tools(tool_call):
    if tool_call.function.name in mcp_client.NAME:
        return mcp_client.run_tool(tool_call)
    
    return run_local_tools(tool_call)


def stream_chat(history):
    stream = client.chat.completions.create(
        model = os.getenv("GROQ_MODEL"),
        messages = history,
        tools = TOOLS,
        stream = True
    )
    full_response = ""
    calls = {}
    label_printed = False
    
    # streaming started
    try:
        for chunk in stream:
            if not chunk.choices:
                continue
            
            delta = chunk.choices[0].delta
            
            # step 1 check, do we have message from LLM
            if delta.content:
                if not label_printed:
                    print("🤖 Assistant: ", end="", flush=True)
                    label_printed = True
                    
                print(delta.content, end="", flush=True)
                full_response += delta.content
            
            # Step 2 check, do we have any tool calls from LLM
            for tc in (delta.tool_calls or []):
                obj = calls.setdefault(
                    tc.index,
                    SimpleNamespace(id = None, function = SimpleNamespace(name = "", arguments = "")),
                )
                
                if tc.id:
                    obj.id = tc.id
                if tc.function and tc.function.name:
                    obj.function.name += tc.function.name
                if tc.function and tc.function.arguments:
                    obj.function.arguments += tc.function.arguments 
    except KeyboardInterrupt:
        print("\n Stopped by you.")
        calls = {}
        
    if label_printed:
        print()  # Move to the next line after the assistant's response
        
    calls_list = []
    for key in sorted(calls):
        calls_list.append(calls[key])
        
    return full_response, calls_list

def build_tool_calls_payload(tool_calls):
    """
    It convers tool_call into expected llist of dictionary format that our API expects in assistant
    
    """
    payload = []
    for tool_call in tool_calls:
        tool_call_dict = {
            "id" : tool_call.id,
            "type" : "function",
            "function" : {
                "name" : tool_call.function.name,
                "arguments" : tool_call.function.arguments
            }
        }
        payload.append(tool_call_dict)
    return payload

def show_chats(chats):
    chat_number = 1
    for chat in chats:
        title = chat["title"]
        count = chat["count"]
        updated_at = chat["updated_at"]
        
        print(f"{chat_number}. {title} ({count} messages) - Last updated: {updated_at}")
        chat_number += 1

# Before starting a new chat, ask user if he wants to load a previous chat or start a new one
existing_chats = list_chats()
if existing_chats:
    last_chat = existing_chats[0]
    answer = input(f"Continue with your last chat \"{last_chat['title']}\"? (y/n): ")
    
    if answer.lower() == 'y':
        data = load_chat(last_chat["path"])
        
        if data is not None:
            messages = [SYSTEM_MESSAGE] + data["messages"]
            chat_file_path = last_chat["path"]
            print(f"Resumed: {last_chat['title']} ({len(data['messages'])} messages)")
    
    # elif KeyboardInterrupt:
    #     print("\nGoodbye!")
    #     exit()


while True:
    try:
        user_input = input("😭 PULKIT: ")
        
        if user_input.lower() in ["exit", "quit", "bye"]:
            print("Goodbye!")
            break
    except KeyboardInterrupt:
        print("\nGoodbye!")
        break
    
    # Now user can give input like /new or /resume or /chats
    command = user_input.strip().lower()
    if command == "/new":
        messages = [SYSTEM_MESSAGE]
        chat_file_path = None  # Reset chat_file_path for a new chat
        print("Started a new chat, old messages are still saved in the chat history")
        continue
    elif command == "/memory":
        facts = long_term_memory.list_facts()
        print("\n".join(f"{fact_id}. {fact}" for fact_id, fact in facts) or "No saved facts found.")
        continue
    elif command == "/clear_memory":
        choice = input("Which fact would you like to delete? Enter the fact ID or 'all' to clear all facts: ").strip()
        if choice.lower() == "all":
            long_term_memory.run_sql("DELETE FROM facts")
            print("All facts cleared.")
        elif choice.isdigit():
            long_term_memory.delete_fact(int(choice))
            print(f"Fact {choice} deleted.")
        else:
            print("Invalid choice.")
    elif command == "/chats":
        chat = list_chats()
        if chat:
            show_chats(chat)
        else:
            print("No saved chats found.")
        
        continue
    elif command == "/resume":
        chats = list_chats()
        if not chats:
            print("No saved chats found.")
            continue
        
        show_chats(chats)
        choice = input("Enter the chat number you want to resume (press Enter to cancel): ")
        choice = choice.strip()
        if not choice:
            print("Resume cancelled.")
            continue
        
        if not choice.isdigit() or int(choice) < 1 or int(choice) > len(chats):
            print("Invalid choice. Continuing...")
            continue
        
        selected_chat = chats[int(choice) - 1]
        data = load_chat(selected_chat["path"])
        if data is None:
            print("Failed to load the selected chat. Continuing...")
            continue
        
        messages = [SYSTEM_MESSAGE] + data["messages"]
        chat_file_path = selected_chat["path"]
        print(f"Resumed: {selected_chat['title']} ({len(data['messages'])} messages)")
        continue


    user_message = {"role": "user", "content": user_input}
    messages.append(user_message)
    

    start_time = time.time()
    
    
    for step in range(MAX_STEPS):
        full_response, tool_calls = stream_chat(messages)
        
        # msg = response.choices[0].message
        if not tool_calls:
            break
        
        log(f"Step {step + 1}: Model requested {len(tool_calls)} tool call(s).")
        
        # messages.append(msg)
        messages.append({
            "role" : "assistant",
            "content" : full_response,
            "tool_calls" : build_tool_calls_payload(tool_calls)
        })
        
        # Process each tool call
        for tool_call in tool_calls:
            fn_result = call_tools(tool_call)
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
        print("🤖 Assistant: " + fallback)
        chat_file_path = save_chat(chat_file_path, messages[1:])
        continue

    end_time = time.time()
    messages.append({
        "role" : "assistant",
        "content" : full_response
    })
    chat_file_path = save_chat(chat_file_path, messages[1:])
    print(f"Execution Time: {end_time - start_time:.2f} seconds\n")