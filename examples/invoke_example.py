"""Example: Invoke a deployed LangGraph chatbot.

Demonstrates the simplest way to call a deployed graph
using RemoteGraph with invoke().

Prerequisites:
    - A running LangGraph API (via `langgraph dev` or `langgraph up`)
    - pip install langgraph langgraph-sdk
"""

from langgraph.pregel.remote import RemoteGraph


def main():
    # Connect to the deployed graph
    remote = RemoteGraph(
        "chatbot",  # Graph ID from langgraph.json
        url="http://localhost:2024",  # Dev server default port
    )

    # Invoke with a simple message
    result = remote.invoke(
        {"messages": [("user", "What is LangGraph?")]},
        config={"configurable": {"thread_id": "example-thread"}},
    )

    # Print the response
    last_message = result["messages"][-1]
    print(f"Response: {last_message.content}")


if __name__ == "__main__":
    main()
