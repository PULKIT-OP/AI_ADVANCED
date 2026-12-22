import asyncio
from fastmcp import Client
from pathlib import Path
# SERVER_PATH = "mcp_servers/weatherMCPserver.py"

SERVER_PATH = "mcp_servers/mcp_knowledgeBase/knowledgebaseMCPserver.py"
SAMPLE_INPUT = {"search_knowledge_base": {"query": "how many leave days are given for maternity leave in zorvex technologies?"}}

def result_to_text(result):
    parts = []
    for item in result.content:
        if(item.type == "text"):
            parts.append(item.text)
    return "\n".join(parts)


async def main():
    async with Client(Path(SERVER_PATH)) as client:
        tools = await client.list_tools()
        print(f"{SERVER_PATH} has {len(tools)} tool(s):")
        for tool in tools:
            print(f"\n---------TOOL {tools.index(tool) + 1}-------------------")
            print("Tool       :", tool.name)
            print("Description:", tool.description)
            print("Parameters :", tool.input_schema)
            
            result = await client.call_tool(tool.name, SAMPLE_INPUT.get(tool.name, {}))
            print("Result     :", result_to_text(result))


asyncio.run(main())