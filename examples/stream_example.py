"""Example: Stream responses from a deployed LangGraph agent.

Demonstrates streaming output from a remote graph to see
intermediate steps and token-by-token responses.

Prerequisites:
    - A running LangGraph API (via `langgraph dev` or `langgraph up`)
    - pip install langgraph langgraph-sdk
"""

from langgraph.pregel.remote import RemoteGraph


def main():
    # Connect to the deployed ReAct agent
    remote = RemoteGraph(
        "react_agent",  # Graph ID from langgraph.json
        url="http://localhost:2024",
    )

    config = {"configurable": {"thread_id": "stream-example"}}
    input_data = {"messages": [("user", "What's the weather in San Francisco?")]}

    # Stream with "updates" mode to see each node's output
    print("Streaming graph execution (updates mode):")
    print("-" * 50)
    for chunk in remote.stream(input_data, config=config, stream_mode="updates"):
        print(chunk)
        print()

    # Stream with "messages" mode for token-by-token output
    print("\nStreaming with messages mode:")
    print("-" * 50)
    for chunk in remote.stream(
        {"messages": [("user", "Tell me about LangGraph")]},
        config={"configurable": {"thread_id": "stream-example-2"}},
        stream_mode="messages",
    ):
        print(chunk, end="", flush=True)
    print()


if __name__ == "__main__":
    main()
