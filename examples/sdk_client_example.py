"""Example: Use the LangGraph SDK client for lower-level API access.

Demonstrates using the SDK client directly for operations like
listing assistants, managing threads, and accessing run history.

Prerequisites:
    - A running LangGraph API (via `langgraph dev` or `langgraph up`)
    - pip install langgraph-sdk
"""

from langgraph_sdk import get_sync_client


def main():
    client = get_sync_client(url="http://localhost:2024")

    # List available assistants (graphs)
    print("Available assistants:")
    assistants = client.assistants.search()
    for assistant in assistants:
        print(f"  - {assistant['assistant_id']}: {assistant.get('name', 'unnamed')}")

    # Create a thread for conversation
    thread = client.threads.create()
    print(f"\nCreated thread: {thread['thread_id']}")

    # Run the chatbot graph on the thread
    result = client.runs.create(
        thread_id=thread["thread_id"],
        assistant_id="chatbot",
        input={"messages": [{"role": "user", "content": "Hello!"}]},
    )
    print(f"Run created: {result['run_id']}")

    # Wait for completion and get the result
    final = client.runs.join(
        thread_id=thread["thread_id"],
        run_id=result["run_id"],
    )
    print(f"Final state: {final}")

    # Get thread state
    state = client.threads.get_state(thread_id=thread["thread_id"])
    print(f"\nThread state: {state['values']}")


if __name__ == "__main__":
    main()
