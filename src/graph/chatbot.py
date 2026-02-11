"""Simple stateful chatbot graph.

A minimal LangGraph graph that maintains conversation history
using the MessagesState schema. This serves as the simplest
deployable graph example.

Usage in langgraph.json:
    "graphs": {"chatbot": "./src/graph/chatbot.py:graph"}
"""

from typing import Annotated, Sequence

from langchain_core.messages import AnyMessage, BaseMessage, HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import MessagesState, add_messages


class ChatState(MessagesState):
    """State for the chatbot graph.

    Inherits `messages` field with the add_messages reducer,
    which handles appending and deduplication of messages.
    """

    pass


def chatbot_node(state: ChatState) -> dict:
    """Process the current conversation and generate a response.

    Args:
        state: Current graph state containing message history.

    Returns:
        Dict with new messages to append to state.
    """
    model = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
    response = model.invoke(state["messages"])
    return {"messages": [response]}


# Build the graph
builder = StateGraph(ChatState)
builder.add_node("chatbot", chatbot_node)
builder.add_edge(START, "chatbot")
builder.add_edge("chatbot", END)

# Compile - this is the object referenced in langgraph.json
graph = builder.compile()
