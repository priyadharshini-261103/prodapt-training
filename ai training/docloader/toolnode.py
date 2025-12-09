import requests
from dotenv import load_dotenv
import os
 
from langchain_core.tools import tool
from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
 
# Load environment variables
load_dotenv()
 
# Get OpenWeather API key from environment variables, assert it's set
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
assert OPENWEATHER_API_KEY, "Set OPENWEATHER_API_KEY in the .env file"
 
 
@tool #wrap the function
def get_current_weather(location: str) -> str:
    """
    Tool function to get current weather information for a city using OpenWeather API.
 
    Args:
        location (str): Name of the city or place to fetch weather for.
 
    Returns:
        str: Formatted weather description or error message.
    """
    # Construct OpenWeather API URL with city name, API key, and metric units (Celsius)
    url = (
        f"http://api.openweathermap.org/data/2.5/weather?q={location}"
        f"&appid={OPENWEATHER_API_KEY}&units=metric"
    )
 
    try:
       
        response = requests.get(url, verify=False)
    except requests.exceptions.RequestException as e:
        # Return error string if request fails (network error, etc.)
        return f"Error during API request: {e}"
 
    # If the API returns anything besides HTTP 200, assume city not found or other error
    if response.status_code != 200:
        return f"City '{location}' not found or API error."
 
    # Parse JSON response
    data = response.json()
    # Extract weather description, temperature, and humidity with fallbacks
    weather = data.get("weather", [{}])[0].get("description", "No description")
    temp = data.get("main", {}).get("temp", "N/A")
    humidity = data.get("main", {}).get("humidity", "N/A")
 
    # Format string summarizing current weather conditions
    return (
        f"Current weather in {location}: {weather.capitalize()}, "
        f"temperature {temp} Celsius, humidity {humidity}%."
    )
 
 
# Create an instance of the ChatOpenAI language model with GPT-4o-mini and zero temperature
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
 
# Bind the weather tool to the LLM, so model can call the tool during conversation
llm_with_tools = llm.bind_tools([get_current_weather])
 
 
# Define the state schema for the conversation messages (inherits from LangGraph's MessagesState)
class AgentState(MessagesState):
    pass
 
 
# Agent node function: invokes the chat model with current messages and appends its response
def agent(state: AgentState) -> AgentState:
    response = llm_with_tools.invoke(state["messages"])
    return {"messages": state["messages"] + [response]}
 
 
# Create a ToolNode with the weather tool responsible for executing tool calls made by the LLM
tool_node = ToolNode([get_current_weather])
 
# bind_tools = "LLM makes a tool call and asks for the tool" and ToolNode = "Receives the tool call and uses the tool to perform the specific task and puts the result into the conversation"
 
 
def build_graph():
    """
    Build the LangGraph workflow graph connecting the agent node and tool node.
 
    Returns:
        Compiled StateGraph instance ready to be invoked.
    """
    graph = StateGraph(AgentState)
 
    # Add the nodes in the execution graph
    graph.add_node("agent", agent)
    graph.add_node("tools", tool_node)
 
    # Define edges: start -> agent
    graph.add_edge(START, "agent")
 
    # Conditional edges based on the agent's output:
    # if model requested tools, send flow to tools node; else end graph
    graph.add_conditional_edges("agent", tools_condition, {"tools": "tools", "__end__": END})
 
    # After tools finish, go back to agent node
    graph.add_edge("tools", "agent")
 
    # Compile the graph for execution
    return graph.compile()
 
 
def main():
    """
    Entry point: runs the LangGraph agent-tool conversation loop.
    """
    graph = build_graph()
 
    # Prompt user for the city/location input
    location = input("Enter the city name to get current weather: ")
 
    # Construct the initial human message prompt asking LLM to get weather for location
    prompt = f"Get current weather for '{location}' using the get_current_weather tool."
 
    # Initialize the conversation state with the human message
    state = {"messages": [HumanMessage(content=prompt)]}
 
    # Invoke the graph to process the conversation
    result = graph.invoke(state)
 
    # Print the conversation messages returned (human, AI, tool responses)
    print("\nConversation:")
    for msg in result["messages"]:
        print(f"{msg.type.upper()}: {msg.content}")
 
 
if __name__ == "__main__":
    main()
 