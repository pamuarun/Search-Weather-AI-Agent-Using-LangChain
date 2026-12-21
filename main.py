
import os
import json
import certifi
import requests

from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain_community.tools.tavily_search import TavilySearchResults

from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    ToolMessage
)

# ==========================================
# LOAD ENV VARIABLES
# ==========================================

os.environ["SSL_CERT_FILE"] = certifi.where()
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
WEATHERSTACK_API_KEY = os.getenv("WEATHERSTACK_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing.")

if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY is missing.")

if not WEATHERSTACK_API_KEY:
    raise ValueError("WEATHERSTACK_API_KEY is missing.")

# ==========================================
# SEARCH TOOL
# ==========================================

search_tool = TavilySearchResults(
    max_results=2,
    tavily_api_key=TAVILY_API_KEY
)

# ==========================================
# WEATHER TOOL
# ==========================================

@tool
def get_weather_data(city: str) -> str:
    """
    Fetch current weather information for a city.
    """

    url = "https://api.weatherstack.com/current"

    params = {
        "access_key": WEATHERSTACK_API_KEY,
        "query": city
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=15
        )

        response.raise_for_status()
        data = response.json()

        if "current" not in data:
            return f"Could not fetch weather data for {city}: {data.get('error', {}).get('info', 'Unknown error')}"

        current = data["current"]

        return (
            f"City: {city}\n"
            f"Temperature: {current['temperature']}°C\n"
            f"Weather: {current['weather_descriptions'][0]}\n"
            f"Humidity: {current['humidity']}%"
        )

    except requests.RequestException as e:
        return f"Weather API request failed: {str(e)}"

# ==========================================
# LLM
# ==========================================

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    api_key=GROQ_API_KEY
)

# ==========================================
# TOOLS
# ==========================================

tools = [
    search_tool,
    get_weather_data
]

# Bind tools to the LLM for native tool calling
llm_with_tools = llm.bind_tools(tools)

# Create a lookup dictionary for tool execution
tool_map = {
    selected_tool.name: selected_tool
    for selected_tool in tools
}

# ==========================================
# AGENT EXECUTION
# ==========================================

def run_agent(query: str):

    messages = [
        SystemMessage(
            content=(
                "You are a helpful AI assistant. "
                "Use the available tools whenever necessary. "
                "For multi-step questions, execute the required tools "
                "and use their results to provide a clear final answer. "
                "Do not invent information."
            )
        ),
        HumanMessage(content=query)
    ]

    max_iterations = 6

    for _ in range(max_iterations):

        response = llm_with_tools.invoke(messages)

        messages.append(response)

        # If no tool calls, return the final answer
        if not response.tool_calls:
            return response.content

        # Execute requested tools
        for tool_call in response.tool_calls:

            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            tool_call_id = tool_call["id"]

            selected_tool = tool_map.get(tool_name)

            if selected_tool is None:
                tool_result = f"Unknown tool: {tool_name}"
            else:
                try:
                    tool_result = selected_tool.invoke(tool_args)

                    if not isinstance(tool_result, str):
                        tool_result = json.dumps(
                            tool_result,
                            default=str
                        )

                except Exception as e:
                    tool_result = f"Tool execution failed: {str(e)}"

            messages.append(
                ToolMessage(
                    content=str(tool_result),
                    tool_call_id=tool_call_id
                )
            )

    return "Maximum tool execution steps reached."

# ==========================================
# RUN
# ==========================================

query = (
    "Find the capital of India "
    "and then find its current weather."
)

print("\n========================")
print("USER QUESTION")
print("========================\n")

print(query)

response = run_agent(query)

print("\n========================")
print("FINAL OUTPUT")
print("========================\n")

print(response)
