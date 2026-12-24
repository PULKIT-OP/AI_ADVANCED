import asyncio
import sys
import json
import threading
from pathlib import Path

from fastmcp import Client
from fastmcp.client.transports import StdioTransport

from utilities.utilities import log


SERVER_FILE = str(Path("mcp_servers/utilityServer.py").resolve())

TOOLS = []      # The MCP tools in the format our our model reads
NAME = set()    # The names of those tools for the router

# Global Variables and it cant be accessed outside of this file
_loop = None        # event loop variable
_client = None      # mcp client variable


# Hands a job to the helper thread and wait for the answer
def _run(coroutine):
    return asyncio.run_coroutine_threadsafe(coroutine, _loop).result()
    # coroutine is the task to run, and _loop(event loop) will run it and send the response


# Get the plain text out of the tool result
def _result_to_text(result):
    parts = []
    for item in result.content:
        if(item.type == "text"):
            parts.append(item.text)
    return "\n".join(parts)


# Turns the MCP tool into a format that our model can read (OpenAI function calling format)
def _to_openai_format(tool):
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.input_schema
        },
    }


async def _connect():
    transport = StdioTransport(command = sys.executable, args = [SERVER_FILE], keep_alive = False)
    client = Client(transport)
    await client.__aenter__()  # Opens the connection and leaves it open
    return client


def start():
    global _loop, _client
    
    _loop = asyncio.new_event_loop() # created a new event loop and assigned to _loop
    threading.Thread(target = _loop.run_forever, daemon = True).start()     # and then started a new thread to run the event loop forever in bg
    
    # connect establish a new connection with MCP server and return the client object that got assigned to _client global variable
    _client = _run(_connect())
    
    tools = _run(_client.list_tools())
    for tool in tools:
        TOOLS.append(_to_openai_format(tool))
        NAME.add(tool.name)


# Run one tool on the server, the same job tools.run_tool does for the local tools
def run_tool(tool_call):
    func_name = tool_call.function.name
    func_args = {}
    
    try:
        arguments = json.loads(tool_call.function.arguments or "{}")
        log(f"🛠️  {func_name}({func_args})  [via MCP]")
        result = _run(_client.call_tool(func_name, arguments))
        text = _result_to_text(result)
        if result.is_error:
            text = f"Error while executing tool '{func_name}': {text}"
    except Exception as e:
        text = f"Error while executing tool '{func_name}': {e}"
    
    log(f"   ↳ Result: {text}")
    return str(text)


# Close the connection
def stop():
    global _client
    
    if _client is not None:
        try:
            _run(_client.__aexit__(None, None, None))  # Closes the connection to the MCP server
        except Exception as e:
            log(f"Couldn't close the connection with MCP server: {e}")
            
        _client = None