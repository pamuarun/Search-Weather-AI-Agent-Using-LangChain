
import os
import json
import requests
import streamlit as st
import certifi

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
WEATHERSTACK_API_KEY = os.getenv("WEATHERSTACK_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing. Add it to your .env file.")

if not WEATHERSTACK_API_KEY:
    raise ValueError("WEATHERSTACK_API_KEY is missing.")

if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY is missing.")

# ==========================================
# STREAMLIT PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="Agentic AI Assistant",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 Agentic AI Assistant")
st.markdown("Search + Weather AI Agent using LangChain")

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

    url = "http://api.weatherstack.com/current"

    params = {
        "access_key": WEATHERSTACK_API_KEY,
        "query": city
    }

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
        f"Humidity: {current['humidity']}%\n"
        f"Wind Speed: {current['wind_speed']} km/h"
    )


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

# ==========================================
# BIND TOOLS
# ==========================================

llm_with_tools = llm.bind_tools(tools)

# Create a tool lookup dictionary
tool_map = {
    tool.name: tool
    for tool in tools
}

# ==========================================
# AGENT EXECUTION FUNCTION
# ==========================================

def run_agent(query):

    messages = [
        SystemMessage(
            content=(
                "You are a helpful AI assistant. "
                "Use the available tools whenever required. "
                "Use Tavily search for web information and "
                "the weather tool for current weather information. "
                "After receiving tool results, provide a clear, "
                "natural and complete answer to the user's question. "
                "Do not invent information."
            )
        ),
        HumanMessage(content=query)
    ]

    max_iterations = 6

    for iteration in range(max_iterations):

        # Ask LLM to decide the next action
        response = llm_with_tools.invoke(messages)

        # Store LLM response
        messages.append(response)

        # Check whether LLM requested any tools
        if not response.tool_calls:
            return response.content

        # Execute requested tools
        for tool_call in response.tool_calls:

            tool_name = tool_call["name"]

            selected_tool = tool_map.get(tool_name)

            if selected_tool is None:

                result = f"Tool {tool_name} is not available."

            else:

                try:
                    result = selected_tool.invoke(
                        tool_call["args"]
                    )

                except Exception as e:
                    result = f"Tool execution failed: {str(e)}"

            # Convert tool result into string
            if not isinstance(result, str):
                result = json.dumps(
                    result,
                    ensure_ascii=False,
                    default=str
                )

            # Send tool output back to LLM
            messages.append(
                ToolMessage(
                    content=result,
                    tool_call_id=tool_call["id"]
                )
            )

    return "Maximum tool-calling iterations reached. Please try a simpler query."


# ==========================================
# UI INPUT
# ==========================================

user_query = st.text_input(
    "Enter your query:",
    placeholder="Example: Find the capital of India and current weather"
)

# ==========================================
# RUN AGENT
# ==========================================

if st.button("Run Agent"):

    if user_query.strip():

        with st.spinner("Agent is thinking..."):

            try:

                response = run_agent(user_query)

                st.success("Response Generated")

                st.markdown("## Final Response")

                st.markdown(response)

            except Exception as e:

                st.error(f"Error: {str(e)}")

    else:

        st.warning("Please enter a query")
