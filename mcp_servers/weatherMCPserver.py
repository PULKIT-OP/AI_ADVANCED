from fastmcp import FastMCP
import requests

mcp = FastMCP("Weather Server")

@mcp.tool()
def get_city_weather(city):
    """Returns the current weather for a given city using the wttr.in service."""
    url = f"https://www.wttr.in/{city}?format=3"
    response = requests.get(url)
    response.raise_for_status()  # It raises an HTTPError if something goes wrong with the request
    return response.text

mcp.run(show_banner=False)