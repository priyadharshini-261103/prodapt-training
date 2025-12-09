# app.py
import os
from dotenv import load_dotenv
load_dotenv()

#Streamlit import
import streamlit as st

# LangChain / OpenAI imports
from langchain.tools import tool
from langchain_openai import ChatOpenAI
#from langchain.agents import create_react_agent
from langchain.agents import create_agent
from langchain_core.prompts import PromptTemplate

# -----------------------
# Simple tool definition
# -----------------------
@tool
def get_weather(city: str) -> str:
    """Simple example tool that returns a fake weather sentence for a given city."""
    # Basic input cleanup
    city = city.strip()
    if not city:
        return "Please provide a city name."
    return f"It's always sunny in {city}!"

# -----------------------
# Streamlit config
# -----------------------
st.set_page_config(page_title="LangChain + OpenAI Chatbot", page_icon="🌤️", layout="centered")
st.title("🌤️ LangChain + OpenAI — Weather Tool Chatbot")
st.markdown(
    "This demo shows a LangChain agent that can call a simple `get_weather` Python tool.\n\n"
    "Enter your OpenAI API key in the sidebar (or set `OPENAI_API_KEY` env var)."
)

# -----------------------
# Sidebar: API key & settings
# -----------------------
with st.sidebar:
    st.header("Settings")
    api_key_input = st.text_input(
        "OpenAI API key",
        value=os.getenv("OPENAI_API_KEY", ""),
        type="password",
        help="Optional: paste key here to avoid setting an environment variable."
    )
    model_name = st.selectbox("Model", ["gpt-4o-mini", "gpt-4.1", "gpt-4o"], index=0)
    temperature = st.slider("Temperature", min_value=0.0, max_value=1.0, value=0.0, step=0.05)

    if api_key_input and api_key_input != os.getenv("OPENAI_API_KEY"):
        os.environ["OPENAI_API_KEY"] = api_key_input

# -----------------------
# Create / cache the model + agent
# -----------------------
@st.cache_resource(show_spinner=False)
def create_agent_instance(model_name: str, temperature: float):
    """
    Build the LangChain OpenAI model and a ReAct-style agent.
    Cached so long-lived objects aren't re-created on every interaction.
    """
    # Create ChatOpenAI wrapper
    llm = ChatOpenAI(
        model=model_name,
        temperature=temperature,
    )

    # Simple system prompt / template to encourage use of tools
    prompt = PromptTemplate.from_template(
        "You are a helpful assistant. Use the available tools when appropriate.\n\n"
        "User question: {input}"
    )

    agent = create_agent(
        model=llm,
        tools=[get_weather],
        
    )
    
    return agent

try:
    agent = create_agent_instance(model_name, temperature)
except Exception as e:
    st.error(f"Failed to create agent: {e}")
    st.stop()

# -----------------------
# Conversation state
# -----------------------
if "history" not in st.session_state:
    # Each entry is a tuple: (role, content)
    st.session_state.history = [
        ("assistant", "Hi — I can call a small `get_weather(city)` tool. Try: \"What's the weather in Mumbai?\"")
    ]

# Display conversation messages
for role, content in st.session_state.history:
    if role == "user":
        st.chat_message("user").write(content)
    else:
        st.chat_message("assistant").write(content)

# -----------------------
# Input area
# -----------------------
with st.form("user_input", clear_on_submit=True):
    user_input = st.text_input("Type your message", placeholder="e.g. What is the weather in San Francisco?")
    send = st.form_submit_button("Send")

if send and user_input:
    # Show the user's message immediately
    st.session_state.history.append(("user", user_input))
    st.chat_message("user").write(user_input)

    # Call the agent synchronously
    with st.spinner("Agent thinking..."):
        try:
            # LangChain agents typically accept {"input": "..."} as used earlier
            # result = agent.invoke({"input": user_input})
            result=agent.invoke({"messages":[{"role":"user","content":user_input}]})
        except Exception as e:
            # Some LangChain versions may use agent.run(...)
            try:
                result_text = agent.run(user_input)
                agent_output = result_text
            except Exception as e2:
                agent_output = f"Agent error: {e} / fallback error: {e2}"
        else:
            # Agent.invoke often returns a dict with "output" or similar
            if isinstance(result, dict):
                # try common keys
            #     agent_output = result.get("output") or result.get("text") or str(result)
            # else:
            #     agent_output = str(result)
                # agent_output = [m.content for m in result.get("messages", []) if m.type == "ai"][-1]
                agent_output=result["messages"][-1].content
            else:
                agent_output = str(result)

    # Append and display assistant reply
    st.session_state.history.append(("assistant", agent_output))
    st.chat_message("assistant").write(agent_output)

# -----------------------
# Footer / tips
# -----------------------
st.markdown("---")
st.caption(
    "Notes: 1) The `get_weather` tool here is a demo — replace with a real API call as needed. "
    "2) If agent creation fails, ensure your OPENAI_API_KEY is valid and your installed LangChain / langchain-openai packages are compatible."
)


