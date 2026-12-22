from dotenv import load_dotenv
import os
import json
from datetime import datetime

load_dotenv()

CHAT_FOLDER = os.getenv("CHAT_FOLDER")

# Save a chat, path = None means its a brand new chat. so we create a file name
# Returns the path of the file
def save_chat(path, messages):
    os.makedirs(CHAT_FOLDER, exist_ok = True)
    
    if path is None:
        filename = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        path = os.path.join(CHAT_FOLDER, f"{filename}.json")
    
    data = {
        "title" : messages[0]["content"][:40],
        "updated_at" : datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "messages" : messages
    }
    
    # write to a temp file first then change its name to the actual file name. This is to avoid data loss in case of a crash while writing
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
    
    os.replace(tmp_path, path)
    return path



# Load one chat. Returns None if the file is not readable or does not exist
def load_chat(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return data



# List the saved chats, most recent updated on top
def list_chats():
    if not os.path.exists(CHAT_FOLDER):
        return []
    
    chats = []
    for chat_file_name in os.listdir(CHAT_FOLDER):
        if not chat_file_name.endswith(".json"):
            continue
        
        path = os.path.join(CHAT_FOLDER, chat_file_name)
        data = load_chat(path)
        
        if data is None:
            print(f"Skipped unreadable chat file: {chat_file_name}")
            continue

        chats.append({
            "path": path,
            "title" : data.get("title", "(Untitled Chat)"),
            "updated_at" : data.get("updated_at", ""),
            "count" : len(data["messages"])
            
        })
    
    # Sort chats by updated_at in descending order
    chats.sort(key = lambda chat:chat["updated_at"], reverse=True)
    return chats

