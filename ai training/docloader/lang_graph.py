# -----------------------------------------------------------
# 1. Load ENV and Initialize Model
# -----------------------------------------------------------
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
 
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
 
model = ChatOpenAI(
    model="gpt-4.1",     # update model as needed
    temperature=0,
    openai_api_key=api_key
)
 
# -----------------------------------------------------------
# 2. Define Tools
# -----------------------------------------------------------
from langchain.tools import tool
 
@tool
def multiply(a: int, b: int) -> int:
    """Multiply a and b"""
    return a * b
 
@tool
def add(a: int, b: int) -> int:
    """Add a and b"""
    return a + b
 
@tool
def divide(a: int, b: int) -> float:
    """Divide a by b"""
    if b == 0:
        return "Error: Division by zero"
    return a / b
 
tools = [add, multiply, divide]
tools_by_name = {t.name: t for t in tools}
 
 
# Model with tool-calling
model_with_tools = model.bind_tools(tools)
 
# -----------------------------------------------------------
# 3. Define State
# -----------------------------------------------------------
from langchain.messages import AnyMessage
from typing_extensions import TypedDict, Annotated
import operator
 
class MessagesState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]
    llm_calls: int
 
# -----------------------------------------------------------
# 4. LLM Node
# -----------------------------------------------------------
from langchain.messages import SystemMessage
 
def llm_node(state):
    return {
        "messages": [
            model_with_tools.invoke(
                [
                    SystemMessage(
                        content="You are a math assistant. Use tools if needed."
                    )
                ]
                + state["messages"]
            )
        ],
        "llm_calls": state.get("llm_calls", 0) + 1
    }
 
# -----------------------------------------------------------
# 5. Tool Node
# -----------------------------------------------------------
from langchain.messages import ToolMessage
 
def tool_node(state):
    last = state["messages"][-1]
    results = []
 
    for tc in last.tool_calls:
        tool = tools_by_name[tc["name"]]
        output = tool.invoke(tc["args"])
        results.append(
            ToolMessage(content=str(output), tool_call_id=tc["id"])
        )
 
    return {"messages": results}
 
# -----------------------------------------------------------
# 6. Logic to Continue
# -----------------------------------------------------------
from typing import Literal
from langgraph.graph import StateGraph, START, END
 
def should_continue(state: MessagesState) -> Literal["tool_node", END]:
    last = state["messages"][-1]
 
    if last.tool_calls:
        return "tool_node"
    return END
 
# -----------------------------------------------------------
# 7. Build LangGraph Agent
# -----------------------------------------------------------
workflow = StateGraph(MessagesState)
 
workflow.add_node("llm_node", llm_node)
workflow.add_node("tool_node", tool_node)
 
workflow.add_edge(START, "llm_node")
workflow.add_conditional_edges(
    "llm_node",
    should_continue,
    ["tool_node", END]
)
workflow.add_edge("tool_node", "llm_node")
 
agent = workflow.compile()
 
# -----------------------------------------------------------
# 8. Run Example
# -----------------------------------------------------------
from langchain.messages import HumanMessage
 
if __name__ == "__main__":
    state = agent.invoke({
        "messages": [
            HumanMessage(content="Multiply 5 and 8, then divide by 2.")
        ]
    })
 
    for msg in state["messages"]:
        msg.pretty_print()
 