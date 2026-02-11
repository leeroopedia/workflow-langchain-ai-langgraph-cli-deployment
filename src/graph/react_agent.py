"""ReAct agent graph with tool calling.

A more advanced graph that uses a ReAct (Reason + Act) loop
with tool calling. The agent can use tools to look up information
and perform actions before responding.

Usage in langgraph.json:
    "graphs": {"react_agent": "./src/graph/react_agent.py:graph"}
"""

from typing import Annotated

from langchain_core.messages import AnyMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import MessagesState, add_messages
from langgraph.prebuilt import ToolNode


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city.

    Args:
        city: Name of the city to get weather for.

    Returns:
        A string describing the current weather.
    """
    # Placeholder implementation - replace with real API call
    return f"The weather in {city} is 72°F and sunny."


@tool
def search(query: str) -> str:
    """Search for information on a topic.

    Args:
        query: The search query string.

    Returns:
        Search results as a string.
    """
    # Placeholder implementation - replace with real search API
    return f"Search results for '{query}': This is a placeholder result."


# Define available tools
tools = [get_weather, search]


class AgentState(MessagesState):
    """State for the ReAct agent graph."""

    pass


def agent_node(state: AgentState) -> dict:
    """Run the LLM with bound tools to decide the next action.

    Args:
        state: Current graph state with message history.

    Returns:
        Dict with the model's response message.
    """
    model = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    model_with_tools = model.bind_tools(tools)
    response = model_with_tools.invoke(state["messages"])
    return {"messages": [response]}


def should_continue(state: AgentState) -> str:
    """Determine whether to call tools or finish.

    Args:
        state: Current graph state.

    Returns:
        "tools" if the last message has tool calls, "end" otherwise.
    """
    last_message = state["messages"][-1]
    if last_message.tool_calls:
        return "tools"
    return "end"


# Build the graph
builder = StateGraph(AgentState)
builder.add_node("agent", agent_node)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", should_continue, {"tools": "tools", "end": END})
builder.add_edge("tools", "agent")

# Compile - this is the object referenced in langgraph.json
graph = builder.compile()
