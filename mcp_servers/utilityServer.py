from fastmcp import FastMCP
from datetime import datetime

mcp = FastMCP("Utility Server")

@mcp.tool()
def get_current_time():
    """Returns current date and time in the format YYYY-MM-DD HH:MM:SS"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@mcp.tool()
def get_user_city():
    """Returns the city of the user"""
    return "Delhi"

mcp.run(show_banner=False)